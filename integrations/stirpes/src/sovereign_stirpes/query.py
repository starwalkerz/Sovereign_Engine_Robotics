"""Read-only conversion and querying of serialized Stirpes records."""
from __future__ import annotations
from .contracts import StirpesRecord
from .fingerprint import fingerprint_from_mapping

def record_from_dict(data):
    fingerprint = fingerprint_from_mapping(dict(data["fingerprint"]))
    return StirpesRecord(
        record_id=str(data["record_id"]),
        session_id=str(data["session_id"]),
        class_hash=str(data["class_hash"]),
        clade_hash=str(data["clade_hash"]),
        fingerprint=fingerprint,
        created_at=str(data["created_at"]),
        payload=dict(data.get("payload", {})),
    )

def records_from_jsonl(path, cipher=None):
    from .store import JSONLSettlementStore
    return JSONLSettlementStore(path, cipher=cipher).read_all()

def clade_transitions(records):
    ordered = sorted(records, key=lambda record: (record.created_at, record.record_id))
    return tuple(
        (left.clade_hash, right.clade_hash)
        for left, right in zip(ordered, ordered[1:])
        if left.clade_hash != right.clade_hash
    )
