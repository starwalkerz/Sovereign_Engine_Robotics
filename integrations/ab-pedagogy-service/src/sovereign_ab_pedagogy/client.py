from __future__ import annotations
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from .config import ServiceConfig

class PedagogyServiceError(RuntimeError): pass
class PedagogyClient:
    def __init__(self,config:ServiceConfig|None=None): self.config=config or ServiceConfig.from_env()
    def post(self,path:str,payload:dict)->dict:
        if path not in {"/v1/axis1/step","/v1/gate/evaluate","/v1/axis2/synthesize"}: raise ValueError("unsupported pedagogy endpoint")
        body=json.dumps(payload,separators=(",",":"),allow_nan=False).encode()
        headers={"Content-Type":"application/json","Accept":"application/json"}
        if self.config.api_key: headers["Authorization"]="Bearer "+self.config.api_key
        req=Request(self.config.base_url+path,data=body,headers=headers,method="POST")
        try:
            with urlopen(req,timeout=self.config.timeout) as response:
                raw=response.read(self.config.max_response_bytes+1)
                if len(raw)>self.config.max_response_bytes: raise PedagogyServiceError("response exceeds configured limit")
        except (URLError,HTTPError,TimeoutError) as exc: raise PedagogyServiceError("external pedagogy service unavailable") from exc
        try: decoded=json.loads(raw)
        except (UnicodeDecodeError,json.JSONDecodeError) as exc: raise PedagogyServiceError("invalid JSON from pedagogy service") from exc
        if not isinstance(decoded,dict) or decoded.get("ok") is not True or not isinstance(decoded.get("result"),dict): raise PedagogyServiceError("service rejected request or returned invalid envelope")
        return decoded["result"]
    def axis1_step(self,payload:dict)->dict: return self.post("/v1/axis1/step",payload)
    def evaluate_gate(self,payload:dict)->dict: return self.post("/v1/gate/evaluate",payload)
    def axis2_synthesize(self,payload:dict)->dict: return self.post("/v1/axis2/synthesize",payload)
