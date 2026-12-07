"""Read-only public and RevealGate-protected lineage analytics."""
from __future__ import annotations
from collections import Counter, defaultdict
from .query import clade_transitions
from .signal import regime_shift as calculate_regime_shift, shannon_entropy, normalized_jsd

class StirpesLens:
    def __init__(self, records, reveal_gate=None):
        self.records = tuple(records)
        self.reveal_gate = reveal_gate

    def clade_census(self):
        return dict(sorted(Counter(record.clade_hash for record in self.records).items()))

    def clade_transitions(self):
        return clade_transitions(self.records)

    def regime_shift(self, recent_n=20, baseline_n=20, threshold=0.25):
        ordered = sorted(self.records, key=lambda record: (record.created_at, record.record_id))
        recent = [record.clade_hash for record in ordered[-recent_n:]] if recent_n else []
        if baseline_n and recent_n:
            baseline = [record.clade_hash for record in ordered[-(recent_n + baseline_n):-recent_n]]
        elif baseline_n:
            baseline = [record.clade_hash for record in ordered[-baseline_n:]]
        else:
            baseline = []
        return calculate_regime_shift(recent, baseline, threshold)

    def entropy(self):
        return shannon_entropy(Counter(record.clade_hash for record in self.records))

    def normalized_jsd(self, recent, baseline):
        return normalized_jsd(recent, baseline)

    def session_clade_matrix(self):
        matrix = defaultdict(Counter)
        for record in self.records:
            matrix[record.session_id][record.clade_hash] += 1
        return {
            session: dict(sorted(counts.items()))
            for session, counts in sorted(matrix.items())
        }

    def _authorize(self, token):
        if self.reveal_gate is None or not self.reveal_gate.authorize(token):
            raise PermissionError("privileged lens query requires RevealGate authorization")

    def verdict_distribution(self, token):
        self._authorize(token)
        return dict(sorted(Counter(
            verdict for record in self.records
            for verdict in record.fingerprint.verdict_codes
        ).items()))

    def proposal_kernel_veto_rates(self, token):
        """Count accepted proposals that the deterministic kernel subsequently vetoed."""
        self._authorize(token)
        observed = vetoes = 0
        accepted_values = {"PASS", "ACCEPT", "ACCEPTED", "VERDICT_PASS"}
        rejected_values = {
            "REJECT", "REJECTED", "SAFETY_VETO", "VERDICT_REJECTED", "VERDICT_SAFETY_VETO"
        }
        for record in self.records:
            proposal = record.payload.get("proposal_verdict")
            kernel = record.payload.get("kernel_verdict")
            if proposal is None or kernel is None:
                continue
            observed += 1
            if str(proposal).upper() in accepted_values and str(kernel).upper() in rejected_values:
                vetoes += 1
        return {
            "observed": observed,
            "vetoes": vetoes,
            "rate": vetoes / observed if observed else 0.0,
        }

    # Short alias retained for ergonomic use.
    def veto_rates(self, token):
        return self.proposal_kernel_veto_rates(token)

    def topology_types(self, token):
        self._authorize(token)
        return dict(sorted(Counter(
            record.fingerprint.topology_type for record in self.records
        ).items()))

    def phylogenetic_metrics(self, traits, token):
        """Return explicitly approximate correlation proxies against supplied numeric traits.

        There is no inferred phylogenetic tree in this estimator. It correlates each
        caller-supplied trait with convergence depth and labels the outputs as proxies.
        """
        self._authorize(token)
        pairs = []
        for record in self.records:
            if record.class_hash not in traits:
                continue
            try:
                trait = float(traits[record.class_hash])
                depth = float(record.fingerprint.convergence_depth)
            except (TypeError, ValueError):
                continue
            if not (trait == trait and depth == depth):
                continue
            pairs.append((trait, depth))
        if len(pairs) < 3:
            return {
                "pagel_lambda_approx": None,
                "blomberg_k_approx": None,
                "n": len(pairs),
                "method": "absolute_pearson_correlation_proxy",
            }
        xs, ys = [item[0] for item in pairs], [item[1] for item in pairs]
        mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
        var_x = sum((x - mean_x) ** 2 for x in xs)
        var_y = sum((y - mean_y) ** 2 for y in ys)
        covariance = sum((x - mean_x) * (y - mean_y) for x, y in pairs)
        correlation = covariance / (var_x * var_y) ** 0.5 if var_x and var_y else 0.0
        proxy = min(1.0, abs(correlation))
        return {
            "pagel_lambda_approx": proxy,
            "blomberg_k_approx": proxy,
            "n": len(pairs),
            "method": "absolute_pearson_correlation_proxy_not_phylogenetic_estimation",
        }
