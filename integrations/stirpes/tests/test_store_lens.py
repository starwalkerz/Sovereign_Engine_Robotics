import pytest
from sovereign_stirpes import (
    fingerprint_from_mapping, StirpesRecorder, InMemorySettlementStore,
    JSONLSettlementStore, HMACCTRCipher, RevealGate, StirpesLens,
    records_from_jsonl, SettlementConfig, SettlementCoordinator,
)

def test_fifo_recorder_and_clade_membership():
    recorder = StirpesRecorder(max_leaf_set_size=2)
    first = fingerprint_from_mapping({"survivor_set": ["a"]})
    second = fingerprint_from_mapping({"survivor_set": ["b"]})
    third = fingerprint_from_mapping({"survivor_set": ["c"]})
    r1 = recorder.record(first)
    r2 = recorder.record(second, clade_members=[r1.class_hash])
    recorder.record(third)
    assert len(recorder.records()) == 2
    assert r2.clade_hash != r2.class_hash

def test_plain_and_encrypted_jsonl_roundtrip_and_authentication(tmp_path):
    fp = fingerprint_from_mapping({"verdict_codes": ["VERDICT_PASS"], "topology_type": "poset"})
    store = JSONLSettlementStore(tmp_path / "plain.jsonl")
    record = StirpesRecorder(store=store).record(fp, "session-a", {"proposal_verdict": "ACCEPTED"})
    loaded = store.read_all()
    assert loaded[0].class_hash == record.class_hash
    assert records_from_jsonl(tmp_path / "plain.jsonl")[0].fingerprint == fp

    cipher = HMACCTRCipher(b"k" * 32)
    encrypted_path = tmp_path / "encrypted.jsonl"
    encrypted_store = JSONLSettlementStore(encrypted_path, cipher=cipher)
    encrypted_store.append(record)
    assert encrypted_store.read_all()[0].record_id == record.record_id
    with pytest.raises(PermissionError):
        JSONLSettlementStore(encrypted_path).read_all()

    import json
    envelope = json.loads(encrypted_path.read_text(encoding="utf-8"))
    token = envelope["encrypted"]
    envelope["encrypted"] = ("A" if token[0] != "A" else "B") + token[1:]
    encrypted_path.write_text(json.dumps(envelope) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="authentication failed"):
        encrypted_store.read_all()

def test_lens_public_and_privileged_queries():
    store = InMemorySettlementStore()
    recorder = StirpesRecorder(store=store)
    records = []
    for index in range(4):
        fp = fingerprint_from_mapping({
            "survivor_set": [f"node-{index}"],
            "topology_type": "poset" if index % 2 == 0 else "graph",
            "convergence_depth": index + 1,
            "verdict_codes": ["VERDICT_PASS"] if index < 3 else ["VERDICT_SAFETY_VETO"],
        })
        records.append(recorder.record(
            fp, "session-1" if index < 2 else "session-2",
            {"proposal_verdict": "ACCEPTED", "kernel_verdict": "SAFETY_VETO"} if index == 3 else {},
        ))
    gate = RevealGate("secret")
    lens = StirpesLens(store.read_all(), gate)
    assert sum(lens.clade_census().values()) == 4
    assert lens.entropy() >= 0
    assert lens.session_clade_matrix()
    assert 0 <= lens.normalized_jsd(["a", "a"], ["b", "b"]) <= 1
    with pytest.raises(PermissionError):
        lens.verdict_distribution("wrong")
    assert lens.verdict_distribution("secret")["VERDICT_PASS"] == 3
    assert lens.proposal_kernel_veto_rates("secret")["vetoes"] == 1
    assert lens.topology_types("secret") == {"graph": 2, "poset": 2}
    traits = {record.class_hash: index for index, record in enumerate(records)}
    assert lens.phylogenetic_metrics(traits, "secret")["n"] == 4

def test_settlement_disabled_by_default_and_injected_backend():
    fp = fingerprint_from_mapping({"survivor_set": ["x"]})
    record = StirpesRecorder().record(fp)
    assert SettlementCoordinator().settle(record)["status"] == "disabled"
    class Backend:
        def settle(self, record):
            return {"transaction": "external-id"}
    coordinator = SettlementCoordinator(
        SettlementConfig(enabled=True, network="custom-chain", backend="mock"),
        backend=Backend(),
    )
    result = coordinator.settle(record)
    assert result["network"] == "custom-chain"
    assert result["result"]["transaction"] == "external-id"
