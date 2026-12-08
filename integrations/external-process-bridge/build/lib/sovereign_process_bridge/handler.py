"""Sovereign action handlers that communicate with isolated worker processes."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
from collections.abc import Mapping
from typing import Any

from sovereign.runtime.dispatcher import ActionContext, ActionResult

from .contracts import PROTOCOL_VERSION, ProcessSpec


def _wire_value(value: Any) -> Any:
    """Convert Sovereign's frozen canonical JSON containers to plain JSON."""
    if isinstance(value, Mapping):
        return {str(key): _wire_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_wire_value(item) for item in value]
    if value is None or isinstance(value, (str, int, bool)):
        return value
    raise TypeError(f"unsupported canonical payload value: {type(value).__name__}")


class ProcessActionHandler:
    """Dispatch one approved Sovereign action to a separately run worker.

    The worker receives only canonical JSON data and the action correlation
    context. It does not receive Python objects, callbacks or kernel references.
    """

    def __init__(self, action_type: str, spec: ProcessSpec) -> None:
        if not isinstance(action_type, str) or not action_type.strip():
            raise ValueError("action_type must be non-empty")
        if not isinstance(spec, ProcessSpec):
            raise TypeError("spec must be a ProcessSpec")
        self.action_type = action_type
        self.spec = spec

    def execute(self, payload: Any, context: ActionContext) -> ActionResult:
        request_id = f"{context.execution_id}:{context.action_ordinal}"
        envelope = {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "action_type": self.action_type,
            "payload": _wire_value(payload),
            "context": {
                "execution_id": context.execution_id,
                "task_id": context.task_id,
                "plan_id": context.plan_id,
                "action_ordinal": context.action_ordinal,
                "idempotency_key": context.idempotency_key,
            },
        }
        try:
            request = json.dumps(envelope, ensure_ascii=False, allow_nan=False,
                                 separators=(",", ":")).encode("utf-8")
        except (TypeError, ValueError) as exc:
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_REQUEST",
                                error_message=type(exc).__name__)
        if len(request) > self.spec.max_request_bytes:
            return ActionResult(False, error_code="PROCESS_BRIDGE_REQUEST_TOO_LARGE",
                                error_message="Worker request exceeds configured size limit.")

        try:
            response_bytes = self._run(request)
        except subprocess.TimeoutExpired:
            return ActionResult(False, error_code="PROCESS_BRIDGE_TIMEOUT",
                                error_message="External worker exceeded its time limit.")
        except _OutputLimitExceeded:
            return ActionResult(False, error_code="PROCESS_BRIDGE_RESPONSE_TOO_LARGE",
                                error_message="External worker response exceeded configured size limit.")
        except _WorkerFailed:
            return ActionResult(False, error_code="PROCESS_BRIDGE_WORKER_FAILED",
                                error_message="External worker exited unsuccessfully.")
        except OSError as exc:
            return ActionResult(False, error_code="PROCESS_BRIDGE_START_FAILED",
                                error_message=type(exc).__name__)

        try:
            response = json.loads(response_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                error_message="External worker did not return valid UTF-8 JSON.")
        if not isinstance(response, Mapping):
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                error_message="External worker response must be a JSON object.")
        if response.get("protocol_version") != PROTOCOL_VERSION:
            return ActionResult(False, error_code="PROCESS_BRIDGE_PROTOCOL_MISMATCH",
                                error_message="External worker protocol version is unsupported.")
        if response.get("request_id") != request_id:
            return ActionResult(False, error_code="PROCESS_BRIDGE_CORRELATION_MISMATCH",
                                error_message="External worker response correlation did not match.")
        success = response.get("success")
        if not isinstance(success, bool):
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                error_message="External worker response has no boolean success field.")
        if success:
            if set(response) != {"protocol_version", "request_id", "success", "output"}:
                return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                    error_message="Successful worker response has unexpected fields.")
            return ActionResult(True, output=response.get("output"))

        if set(response) - {"protocol_version", "request_id", "success", "error_code", "error_message"}:
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                error_message="Failed worker response has unexpected fields.")
        code = response.get("error_code", "EXTERNAL_WORKER_FAILED")
        message = response.get("error_message", "External worker reported failure.")
        if not isinstance(code, str) or not code or not isinstance(message, str):
            return ActionResult(False, error_code="PROCESS_BRIDGE_INVALID_RESPONSE",
                                error_message="External worker failure fields are invalid.")
        return ActionResult(False, error_code=code[:100], error_message=message[:500])

    @staticmethod
    def _kill_process_tree(process: subprocess.Popen[bytes]) -> None:
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except (ProcessLookupError, PermissionError, OSError):
            try:
                process.kill()
            except OSError:
                pass

    def _run(self, request: bytes) -> bytes:
        process = subprocess.Popen(
            self.spec.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=self.spec.cwd,
            env=dict(self.spec.env),
            shell=False,
            close_fds=True,
            start_new_session=(os.name == "posix"),
        )
        assert process.stdin is not None and process.stdout is not None
        output = bytearray()
        exceeded = threading.Event()

        def drain_stdout() -> None:
            while True:
                chunk = process.stdout.read(65536)
                if not chunk:
                    break
                output.extend(chunk)
                if len(output) > self.spec.max_response_bytes:
                    exceeded.set()
                    self._kill_process_tree(process)
                    break

        reader = threading.Thread(target=drain_stdout, daemon=True)
        reader.start()
        try:
            process.stdin.write(request)
            process.stdin.close()
            try:
                return_code = process.wait(timeout=self.spec.timeout_seconds)
            except subprocess.TimeoutExpired:
                self._kill_process_tree(process)
                process.wait()
                raise
        finally:
            try:
                process.stdin.close()
            except OSError:
                pass
            reader.join(timeout=2.0)
            if process.poll() is None:
                self._kill_process_tree(process)
                process.wait()
            elif os.name == "posix":
                # A one-shot worker must not leave detached descendants behind.
                self._kill_process_tree(process)
            reader.join(timeout=1.0)
        if exceeded.is_set():
            raise _OutputLimitExceeded
        if reader.is_alive():
            raise _WorkerFailed("external worker stdout did not close")
        if return_code != 0:
            raise _WorkerFailed(f"external worker exited with status {return_code}")
        return bytes(output)


class _OutputLimitExceeded(Exception):
    pass


class _WorkerFailed(Exception):
    pass


class ProcessIntegrationAdapter:
    """Operator-configured collection of action workers for install_integration."""

    def __init__(self, workers: Mapping[str, ProcessSpec]) -> None:
        if not isinstance(workers, Mapping) or not workers:
            raise ValueError("workers must be a non-empty action_type mapping")
        clean: dict[str, ProcessSpec] = {}
        for action_type, spec in workers.items():
            if not isinstance(action_type, str) or not action_type.strip():
                raise ValueError("worker action types must be non-empty strings")
            if not isinstance(spec, ProcessSpec):
                raise TypeError("each worker must have a ProcessSpec")
            clean[action_type] = spec
        self._workers = clean

    def handlers(self) -> Mapping[str, ProcessActionHandler]:
        return {key: ProcessActionHandler(key, spec) for key, spec in self._workers.items()}
