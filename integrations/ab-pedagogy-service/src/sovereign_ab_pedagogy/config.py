from __future__ import annotations
from dataclasses import dataclass
import os

@dataclass(frozen=True,slots=True)
class ServiceConfig:
    base_url:str="http://127.0.0.1:8765"
    api_key:str|None=None
    timeout:float=10.0
    max_response_bytes:int=1_000_000
    @classmethod
    def from_env(cls)->"ServiceConfig":
        return cls(os.getenv("SOVEREIGN_AB_PEDAGOGY_BASE_URL","http://127.0.0.1:8765").rstrip("/"),os.getenv("SOVEREIGN_AB_PEDAGOGY_API_KEY"),float(os.getenv("SOVEREIGN_AB_PEDAGOGY_TIMEOUT","10")),int(os.getenv("SOVEREIGN_AB_PEDAGOGY_MAX_RESPONSE_BYTES","1000000")))
    def __post_init__(self):
        if not self.base_url.startswith(("http://","https://")): raise ValueError("base_url must be HTTP(S)")
        if self.timeout<=0 or self.max_response_bytes<=0: raise ValueError("timeout and response limit must be positive")
