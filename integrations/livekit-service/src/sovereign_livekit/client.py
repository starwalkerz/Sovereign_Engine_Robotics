"""LiveKit Server API (Twirp) client using only Python's standard library."""
from __future__ import annotations
import base64, hashlib, hmac, json, time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from typing import Any, Mapping
from .config import LiveKitConfig

class LiveKitError(RuntimeError): """LiveKit transport, API or response error."""

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

class LiveKitClient:
    def __init__(self, config: LiveKitConfig): self.config=config

    def list_rooms(self, names: list[str] | None = None) -> Any:
        body={} if names is None else {"names": self._names(names)}
        return self._twirp("livekit.RoomService", "ListRooms", body)

    def create_room(self, name: str, *, empty_timeout: int = 300, max_participants: int = 20) -> Any:
        return self._twirp("livekit.RoomService", "CreateRoom", {
            "name": self._room(name), "emptyTimeout": self._bounded_int(empty_timeout, "empty_timeout", 0, 86400),
            "maxParticipants": self._bounded_int(max_participants, "max_participants", 1, 10000),
        })

    def delete_room(self, name: str) -> Any:
        return self._twirp("livekit.RoomService", "DeleteRoom", {"room": self._room(name)})

    def list_participants(self, room: str) -> Any:
        return self._twirp("livekit.RoomService", "ListParticipants", {"room": self._room(room)})

    def remove_participant(self, room: str, identity: str) -> Any:
        return self._twirp("livekit.RoomService", "RemoveParticipant", {"room": self._room(room), "identity": self._identity(identity)})

    def create_agent_dispatch(self, room: str, agent_name: str, *, metadata: str = "") -> Any:
        if not isinstance(metadata, str) or len(metadata) > 4000: raise ValueError("metadata must be a string of at most 4000 characters")
        return self._twirp("livekit.AgentDispatchService", "CreateAgentDispatch", {
            "dispatch": {"agentName": self._identity(agent_name), "room": self._room(room), "metadata": metadata}
        })

    def list_agent_dispatches(self, room: str) -> Any:
        return self._twirp("livekit.AgentDispatchService", "ListAgentDispatch", {"room": self._room(room)})

    @staticmethod
    def _room(value: str) -> str:
        if not isinstance(value,str) or not value.strip() or len(value)>128 or any(ord(c)<32 for c in value): raise ValueError("room must be 1..128 printable characters")
        return value
    @staticmethod
    def _identity(value: str) -> str:
        if not isinstance(value,str) or not value.strip() or len(value)>128 or any(ord(c)<32 for c in value): raise ValueError("identity must be 1..128 printable characters")
        return value
    @classmethod
    def _names(cls, values: list[str]) -> list[str]:
        if not isinstance(values,list) or len(values)>100: raise ValueError("names must be an array of at most 100 room names")
        return [cls._room(v) for v in values]
    @staticmethod
    def _bounded_int(value: int, name: str, low: int, high: int) -> int:
        if isinstance(value,bool) or not isinstance(value,int) or not low<=value<=high: raise ValueError(f"{name} must be an integer from {low} to {high}")
        return value

    def _token(self) -> str:
        now=int(time.time())
        header=_b64(json.dumps({"alg":"HS256","typ":"JWT"},separators=(",",":")).encode())
        payload=_b64(json.dumps({"iss":self.config.api_key,"sub":"sovereign-service-adapter","nbf":now-5,"iat":now,"exp":now+300,"video":{"roomList":True,"roomCreate":True,"roomAdmin":True}},separators=(",",":")).encode())
        signing=f"{header}.{payload}".encode("ascii")
        signature=_b64(hmac.new(self.config.api_secret.encode(),signing,hashlib.sha256).digest())
        return f"{header}.{payload}.{signature}"

    def _twirp(self, service: str, method: str, body: Mapping[str, Any]) -> Any:
        raw=json.dumps(dict(body),ensure_ascii=False,allow_nan=False,separators=(",",":")).encode("utf-8")
        request=Request(self.config.url.rstrip("/")+f"/twirp/{service}/{method}",data=raw,method="POST",headers={"Authorization":"Bearer "+self._token(),"Content-Type":"application/json","Accept":"application/json"})
        try:
            with urlopen(request,timeout=self.config.timeout_seconds) as response: data=response.read(self.config.max_response_bytes+1)
        except HTTPError as exc: raise LiveKitError(f"LiveKit returned HTTP {exc.code}") from exc
        except (URLError,TimeoutError,OSError) as exc: raise LiveKitError("LiveKit service is unavailable") from exc
        if len(data)>self.config.max_response_bytes: raise LiveKitError("LiveKit response exceeds configured size limit")
        if not data: return {}
        try: result=json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError) as exc: raise LiveKitError("LiveKit returned invalid JSON") from exc
        if not isinstance(result,(dict,list)): raise LiveKitError("LiveKit response must be a JSON object or array")
        return result
