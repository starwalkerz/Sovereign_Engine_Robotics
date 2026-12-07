"""Eros: read-only, scope-bounded retrieval from the Stirpes Lens."""
from __future__ import annotations
from .contracts import EnginePermit, EvidenceBundle, EvidenceRecord


def _matches(record, permit: EnginePermit) -> bool:
    payload = dict(getattr(record, "payload", {}) or {})
    # Exact provenance is required. Unscoped legacy records are not silently mixed in.
    return (
        payload.get("domain_id") == permit.domain_id
        and payload.get("context_id") == permit.context_id
        and payload.get("context_hash") == permit.context_hash
    )


class Eros:
    """Reads an already-authorized StirpesLens; never writes or reveals privileged data."""
    def __init__(self, stirpes_lens) -> None:
        if not hasattr(stirpes_lens, "records"):
            raise TypeError("stirpes_lens must expose its read-only records")
        self._lens = stirpes_lens

    def inspect(self, permit: EnginePermit, max_evidence: int = 200) -> EvidenceBundle:
        if not permit.authorized or not permit.consulted_daemons:
            raise PermissionError("main engine authorization and daemon consultation are required")
        raw = sorted(
            (r for r in self._lens.records if _matches(r, permit)),
            key=lambda r: (r.created_at, r.record_id),
        )
        selected = [EvidenceRecord(
            record_id=record.record_id, session_id=record.session_id,
            clade_hash=record.clade_hash, created_at=record.created_at,
            topology_type=record.fingerprint.topology_type,
            verdict_codes=tuple(record.fingerprint.verdict_codes),
            payload=dict(record.payload or {}),
        ) for record in raw]
        selected = selected[-max_evidence:]
        # Re-run the public Stirpes Lens queries on the authorized record subset.
        from sovereign_stirpes.lens import StirpesLens
        scoped_lens = StirpesLens(tuple(raw_record for raw_record in raw
                                        if any(item.record_id == raw_record.record_id for item in selected)))
        counts = scoped_lens.clade_census()
        transitions = scoped_lens.clade_transitions()
        return EvidenceBundle(
            task_id=permit.task_id, domain_id=permit.domain_id,
            context_id=permit.context_id, context_hash=permit.context_hash,
            state_revision=permit.state_revision, consulted_daemons=permit.consulted_daemons,
            records=tuple(selected), clade_census=dict(sorted(counts.items())),
            transitions=transitions,
        )
