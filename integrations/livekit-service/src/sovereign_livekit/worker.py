"""One-shot worker implementing the existing Sovereign process-bridge envelope."""
from __future__ import annotations
import json, os, sys
from typing import Any, Mapping
from .client import LiveKitClient
from .config import LiveKitConfig

class LiveKitRequestError(ValueError): pass

def _registry() -> dict[str,dict[str,Any]]:
    raw=os.environ.get("SOVEREIGN_LIVEKIT_ACTIONS_JSON","")
    if not raw: raise LiveKitRequestError("operator action allowlist is not configured")
    try: items=json.loads(raw)
    except json.JSONDecodeError as exc: raise LiveKitRequestError("action allowlist is invalid JSON") from exc
    if not isinstance(items,list): raise LiveKitRequestError("action allowlist must be a JSON array")
    result={}
    for item in items:
        if not isinstance(item,dict) or set(item)-{"action_type","operation","required_fields"}: raise LiveKitRequestError("action allowlist entry has unexpected fields")
        action,op=item.get("action_type"),item.get("operation")
        if not isinstance(action,str) or not action.strip() or action in result: raise LiveKitRequestError("action types must be unique non-empty strings")
        if op not in {"list_rooms","create_room","delete_room","list_participants","remove_participant","create_agent_dispatch","list_agent_dispatches"}: raise LiveKitRequestError("unsupported LiveKit operation in operator allowlist")
        required=item.get("required_fields",[])
        if not isinstance(required,list) or any(not isinstance(x,str) or not x for x in required): raise LiveKitRequestError("required_fields must be an array of non-empty strings")
        result[action]={"operation":op,"required_fields":tuple(required)}
    return result

def handle(request: Mapping[str,Any]) -> dict[str,Any]:
    if not isinstance(request,Mapping) or set(request)!={"protocol_version","request_id","action_type","payload","context"}: raise LiveKitRequestError("bridge request has unexpected fields")
    if request["protocol_version"]!=1: raise LiveKitRequestError("unsupported bridge protocol version")
    rid,action,payload,context=request["request_id"],request["action_type"],request["payload"],request["context"]
    if not isinstance(rid,str) or not rid or not isinstance(action,str): raise LiveKitRequestError("request correlation and action type are required")
    if not isinstance(payload,dict) or not isinstance(context,dict): raise LiveKitRequestError("payload and context must be JSON objects")
    if set(context)!={"execution_id","task_id","plan_id","action_ordinal","idempotency_key"} or not context.get("idempotency_key"): raise LiveKitRequestError("complete Sovereign dispatch context and idempotency key are required")
    contract=_registry().get(action)
    if contract is None: raise LiveKitRequestError("action type is not allowlisted")
    op=contract["operation"]
    allowed={"list_rooms":{"names"},"create_room":{"name","empty_timeout","max_participants"},"delete_room":{"name"},"list_participants":{"room"},"remove_participant":{"room","identity"},"create_agent_dispatch":{"room","agent_name","metadata"},"list_agent_dispatches":{"room"}}[op]
    if set(payload)-allowed: raise LiveKitRequestError("payload contains fields not supported by this operation")
    if set(contract["required_fields"])-set(payload): raise LiveKitRequestError("payload is missing required fields")
    client=LiveKitClient(LiveKitConfig.from_env())
    if op=="list_rooms": output=client.list_rooms(payload.get("names"))
    elif op=="create_room": output=client.create_room(payload["name"],empty_timeout=payload.get("empty_timeout",300),max_participants=payload.get("max_participants",20))
    elif op=="delete_room": output=client.delete_room(payload["name"])
    elif op=="list_participants": output=client.list_participants(payload["room"])
    elif op=="remove_participant": output=client.remove_participant(payload["room"],payload["identity"])
    elif op=="create_agent_dispatch": output=client.create_agent_dispatch(payload["room"],payload["agent_name"],metadata=payload.get("metadata",""))
    else: output=client.list_agent_dispatches(payload["room"])
    return {"protocol_version":1,"request_id":rid,"success":True,"output":{"service":"livekit","operation":op,"data":output,"untrusted":True}}

def main() -> int:
    try:
        raw=sys.stdin.buffer.read(1_000_001)
        if len(raw)>1_000_000: raise LiveKitRequestError("request exceeds worker limit")
        request=json.loads(raw.decode("utf-8")); response=handle(request)
        sys.stdout.write(json.dumps(response,ensure_ascii=False,allow_nan=False,separators=(",",":"))); return 0
    except Exception as exc:
        rid="unknown"
        try:
            if isinstance(locals().get("request"),dict): rid=request.get("request_id","unknown")
        except Exception: pass
        response={"protocol_version":1,"request_id":rid if isinstance(rid,str) else "unknown","success":False,"error_code":"LIVEKIT_WORKER_REJECTED","error_message":str(exc)[:500]}
        sys.stdout.write(json.dumps(response,ensure_ascii=False,allow_nan=False,separators=(",",":"))); return 0

if __name__=="__main__": raise SystemExit(main())
