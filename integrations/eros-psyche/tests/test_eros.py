from types import SimpleNamespace

from sovereign_eros_psyche.contracts import EnginePermit
from sovereign_stirpes import Fingerprint
from sovereign_eros_psyche.eros import Eros


def record(record_id, domain="robotics", context="pick-place", context_hash="ctx-1"):
    return SimpleNamespace(
        record_id=record_id, session_id="session-a", clade_hash="clade-a",
        created_at=f"2026-01-0{record_id[-1]}T00:00:00Z",
        fingerprint=Fingerprint(ranking=(record_id,), survivor_set=(record_id,), topology_type="test", verdict_codes=("VERDICT_PASS",)),
        payload={"domain_id": domain, "context_id": context, "context_hash": context_hash},
    )


def test_eros_requires_exact_engine_context_and_excludes_legacy_records():
    records = [record("r1"), record("r2", context="other"),
               record("r3", context_hash="other"),
               SimpleNamespace(**{**record("r4").__dict__, "payload": {}})]
    lens = SimpleNamespace(records=records)
    permit = EnginePermit(True, "task-1", "robotics", "pick-place", "ctx-1", 4, ("domain-daemon", "task-daemon"))
    result = Eros(lens).inspect(permit)
    assert [item.record_id for item in result.records] == ["r1"]
    assert result.domain_id == "robotics"
    assert result.context_hash == "ctx-1"


def test_eros_rejects_missing_daemon_attestation():
    permit = EnginePermit(True, "task-1", "robotics", "pick-place", "ctx-1", 4, ())
    try:
        Eros(SimpleNamespace(records=[])).inspect(permit)
    except PermissionError:
        pass
    else:
        raise AssertionError("missing daemon attestations must fail closed")
