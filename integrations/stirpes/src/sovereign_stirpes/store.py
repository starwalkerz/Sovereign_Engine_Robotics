"""Append-only stores and a pluggable authenticated payload-cipher boundary."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import asdict
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
from .contracts import StirpesRecord

class AbstractSettlementStore(ABC):
    @abstractmethod
    def append(self, record: StirpesRecord):
        raise NotImplementedError

    @abstractmethod
    def read_all(self):
        raise NotImplementedError

class InMemorySettlementStore(AbstractSettlementStore):
    def __init__(self):
        self._records = []

    def append(self, record):
        self._records.append(record)

    def read_all(self):
        return tuple(self._records)

class HMACCTRCipher:
    """Stdlib encrypt-then-MAC stream construction for tests/controlled use.

    Prefer a reviewed AEAD implementation in production. A fresh random nonce is
    generated for each encryption; key material is domain-separated for stream/MAC.
    """
    def __init__(self, key: bytes):
        if not isinstance(key, bytes) or len(key) < 32:
            raise ValueError("key must be bytes of at least 32 bytes")
        self._enc_key = hashlib.sha256(b"sovereign-stirpes/enc/" + key).digest()
        self._mac_key = hashlib.sha256(b"sovereign-stirpes/mac/" + key).digest()

    def _stream(self, nonce, length):
        blocks = []
        counter = 0
        size = 0
        while size < length:
            block = hmac.new(
                self._enc_key, nonce + counter.to_bytes(8, "big"), hashlib.sha256
            ).digest()
            blocks.append(block)
            size += len(block)
            counter += 1
        return b"".join(blocks)[:length]

    def encrypt(self, plaintext: bytes, associated_data: bytes = b"") -> bytes:
        if not isinstance(plaintext, bytes) or not isinstance(associated_data, bytes):
            raise TypeError("plaintext and associated_data must be bytes")
        nonce = os.urandom(16)
        stream = self._stream(nonce, len(plaintext))
        body = bytes(left ^ right for left, right in zip(plaintext, stream))
        tag = hmac.new(self._mac_key, associated_data + nonce + body, hashlib.sha256).digest()
        return nonce + tag + body

    def decrypt(self, ciphertext: bytes, associated_data: bytes = b"") -> bytes:
        if len(ciphertext) < 48:
            raise ValueError("invalid ciphertext")
        nonce, tag, body = ciphertext[:16], ciphertext[16:48], ciphertext[48:]
        expected = hmac.new(
            self._mac_key, associated_data + nonce + body, hashlib.sha256
        ).digest()
        if not hmac.compare_digest(tag, expected):
            raise ValueError("authentication failed")
        stream = self._stream(nonce, len(body))
        return bytes(left ^ right for left, right in zip(body, stream))

def _record_to_dict(record):
    return asdict(record)

class JSONLSettlementStore(AbstractSettlementStore):
    ASSOCIATED_DATA = b"sovereign-stirpes-jsonl-v1"

    def __init__(self, path, cipher=None):
        self.path = Path(path)
        self.cipher = cipher
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, record):
        raw = json.dumps(
            _record_to_dict(record), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        if self.cipher is not None:
            envelope = {
                "encrypted": base64.b64encode(
                    self.cipher.encrypt(raw, self.ASSOCIATED_DATA)
                ).decode("ascii")
            }
        else:
            envelope = {"record": json.loads(raw)}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(envelope, sort_keys=True, separators=(",", ":")) + "\n")

    def read_all(self):
        from .query import record_from_dict
        if not self.path.exists():
            return tuple()
        records = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            envelope = json.loads(line)
            if "encrypted" in envelope:
                if self.cipher is None:
                    raise PermissionError("cipher required to read encrypted settlement store")
                raw = self.cipher.decrypt(
                    base64.b64decode(envelope["encrypted"]), self.ASSOCIATED_DATA
                )
                payload = json.loads(raw.decode("utf-8"))
            else:
                payload = envelope["record"]
            records.append(record_from_dict(payload))
        return tuple(records)
