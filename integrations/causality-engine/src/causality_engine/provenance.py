
"""Evidence and provenance records."""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    description: str
    source: str
    observed_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )


@dataclass
class ProvenanceLedger:
    records: dict[str, EvidenceRecord] = field(
        default_factory=dict
    )
    relations: dict[str, tuple[str, ...]] = field(
        default_factory=dict
    )

    def add_evidence(self, record):
        if record.evidence_id in self.records:
            raise ValueError("Duplicate evidence ID")
        self.records[record.evidence_id] = record

    def attach(self, relation_id, evidence_ids):
        missing = set(evidence_ids) - set(self.records)

        if missing:
            raise KeyError(f"Unknown evidence: {sorted(missing)}")

        self.relations[relation_id] = tuple(evidence_ids)

    def evidence_for(self, relation_id):
        return tuple(
            self.records[evidence_id]
            for evidence_id in self.relations.get(
                relation_id, ()
            )
        )
