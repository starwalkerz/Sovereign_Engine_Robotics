"""Psyche: bounded hypothesis synthesis and validation."""
from __future__ import annotations
from collections import Counter
from .contracts import EvidenceBundle, Hypothesis, HypothesisGenerator, SisterView


class Psyche:
    def __init__(self, generator: HypothesisGenerator) -> None:
        self._generator = generator

    @staticmethod
    def _bounded_evidence(evidence: EvidenceBundle, scope):
        records = [r for r in evidence.records
                   if (not scope.allowed_clades or r.clade_hash in scope.allowed_clades)
                   and r.clade_hash not in scope.excluded_clades
                   and (not scope.allowed_sessions or r.session_id in scope.allowed_sessions)
                   and r.session_id not in scope.excluded_sessions]
        records = records[-scope.max_records:]
        census = Counter(r.clade_hash for r in records)
        transitions = tuple((a.clade_hash, b.clade_hash)
                           for a, b in zip(records, records[1:])
                           if a.clade_hash != b.clade_hash)
        # Build a bounded UPGMA similarity guide tree from the scoped Stirpes clades.
        # This is a similarity tree, not an asserted causal/ancestor relationship.
        representatives = {}
        for record in records:
            if record.fingerprint is not None:
                representatives.setdefault(record.clade_hash, record.fingerprint)
        labels = sorted(representatives)
        tree = {}
        if labels:
            from sovereign_stirpes.distance import moduli_distance
            from sovereign_stirpes.tree import upgma
            included = labels[:128]
            distances = {
                (left, right): moduli_distance(representatives[left], representatives[right])
                for index, left in enumerate(included)
                for right in included[index + 1:]
            }
            tree = upgma(included, distances)
            tree["included_clades"] = included
            tree["omitted_clades"] = labels[128:]
            tree["tree_kind"] = "fingerprint_similarity_guide_tree"
        return EvidenceBundle(
            task_id=evidence.task_id, domain_id=evidence.domain_id,
            context_id=evidence.context_id, context_hash=evidence.context_hash,
            state_revision=evidence.state_revision, consulted_daemons=evidence.consulted_daemons,
            records=tuple(records), clade_census=dict(sorted(census.items())),
            transitions=transitions, lineage_tree=tree,
        )

    def sisters(self, evidence: EvidenceBundle, llm_scope, transformer_scope):
        return (
            SisterView("llm", llm_scope.name, llm_scope.instructions,
                       self._bounded_evidence(evidence, llm_scope)),
            SisterView("transformer", transformer_scope.name, transformer_scope.instructions,
                       self._bounded_evidence(evidence, transformer_scope)),
        )

    def form_hypotheses(self, domain, evidence: EvidenceBundle, llm_view: SisterView,
                        transformer_view: SisterView) -> tuple[Hypothesis, ...]:
        hypotheses = tuple(self._generator.generate(domain, evidence, llm_view, transformer_view))
        known = {record.record_id for record in llm_view.evidence.records}
        known.update(record.record_id for record in transformer_view.evidence.records)
        if len(hypotheses) > 64:
            raise ValueError("hypothesis generator exceeded the 64-item bound")
        for item in hypotheses:
            if not isinstance(item, Hypothesis):
                raise TypeError("generator must return Hypothesis objects")
            if not set(item.evidence_ids).issubset(known):
                raise ValueError("hypothesis references evidence outside Eros' authorized view")
        return hypotheses
