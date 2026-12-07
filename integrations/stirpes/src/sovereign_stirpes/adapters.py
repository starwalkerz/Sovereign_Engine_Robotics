"""Read-only adapters for completed upstream artifacts; no upstream imports."""
from __future__ import annotations
import hashlib
import json
import math
from collections.abc import Mapping
from .fingerprint import fingerprint_from_mapping

def _stable(value):
    if hasattr(value, "predicate") and hasattr(value, "arguments"):
        value = {"predicate": value.predicate, "arguments": list(value.arguments)}
    elif isinstance(value, Mapping):
        value = {str(k): _stable(v) for k, v in sorted(value.items(), key=lambda item: str(item[0]))}
    elif isinstance(value, (tuple, list, set, frozenset)):
        values = [_stable(v) for v in value]
        value = sorted(values, key=repr) if isinstance(value, (set, frozenset)) else values
    elif hasattr(value, "__dict__"):
        value = {k: _stable(v) for k, v in sorted(vars(value).items()) if not k.startswith("_")}
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)

def _digest(value):
    raw = json.dumps(_stable(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=repr, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def _fact_id(fact):
    if hasattr(fact, "predicate") and hasattr(fact, "arguments"):
        body = {"predicate": fact.predicate, "arguments": list(fact.arguments)}
    else:
        body = _stable(fact)
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=repr)

def reasoning_result_fingerprint(result, meta_assessment=None):
    """Fingerprint actual sovereign_reasoning ReasoningResult/MetaAssessment objects."""
    facts = tuple(getattr(result, "facts", ()))
    added = tuple(getattr(result, "added_facts", ()))
    derivations = tuple(getattr(result, "derivations", ()))
    iterations = int(getattr(result, "iterations", 0))
    converged = bool(getattr(result, "converged", False))
    fact_ids = tuple(sorted(_fact_id(f) for f in facts))
    added_ids = tuple(sorted(_fact_id(f) for f in added))
    topology = []
    for fact in facts:
        pred = str(getattr(fact, "predicate", "fact"))
        topology.append((_fact_id(fact), pred))
    rule_trace = tuple(sorted(
        (str(getattr(d, "rule_name", "")), int(getattr(d, "iteration", 0)))
        for d in derivations
    ))
    meta = meta_assessment
    meta_warnings = tuple(getattr(meta, "warnings", ())) if meta is not None else ()
    recommendation = str(getattr(meta, "recommendation", "")) if meta is not None else ""
    meta_derived = getattr(meta, "derived_count", len(added)) if meta is not None else len(added)
    meta_duplicates = getattr(meta, "duplicate_derivations", 0) if meta is not None else 0
    return fingerprint_from_mapping({
        "ranking": added_ids,
        "survivor_set": fact_ids,
        "topology": topology,
        "topology_type": "reasoning_fact_graph",
        "convergence_depth": iterations,
        "composite_scores": {
            "fact_count": len(facts),
            "derived_fact_count": len(added),
            "derivation_count": len(derivations),
            "duplicate_derivation_count": int(meta_duplicates),
        },
        "modules": [
            ("reasoning_cycle", "closure", float(iterations), _digest(rule_trace)),
            ("meta_reasoning", "assessment", float(meta_derived), _digest((meta_warnings, recommendation))),
        ],
        "verdict_codes": ["VERDICT_PASS" if converged else "VERDICT_CONVERGENCE_BOUND"],
        "metadata": {
            "meta_recommendation": recommendation,
            "meta_warnings": "|".join(map(str, meta_warnings)),
        },
    })

def causal_poset_fingerprint(poset, profiles=None):
    """Fingerprint a real CausalPoset and optional GeometryProfile records.

    `profiles` may be a mapping keyed by event ID or an iterable of profile
    objects returned by causality_engine.geometry.profile().
    """
    events = getattr(poset, "events")
    edges_map = getattr(poset, "edges")
    event_ids = tuple(sorted(map(str, events.keys())))
    edges = tuple(sorted((str(source), str(target)) for source, targets in edges_map.items() for target in targets))
    order = tuple(map(str, poset.topological_order()))
    supplied_profiles = {}
    if profiles is not None:
        if isinstance(profiles, Mapping):
            supplied_profiles = dict(profiles)
        else:
            supplied_profiles = {
                str(getattr(item, "event_id")): item for item in profiles
            }
    topology = []
    confidence = {}
    measures = []
    past_depths, future_depths, connectivities, interval_densities = [], [], [], []
    for event_id in event_ids:
        event = events[event_id]
        ancestors = tuple(poset.ancestors(event_id))
        descendants = tuple(poset.descendants(event_id))
        profile = supplied_profiles.get(event_id)
        past_depth = int(getattr(profile, "past_depth", len(ancestors)))
        future_depth = int(getattr(profile, "future_depth", len(descendants)))
        degree = int(getattr(profile, "local_connectivity",
                             len(poset.predecessors(event_id)) + len(poset.successors(event_id))))
        neighbourhood = set(ancestors) | set(descendants)
        possible = len(neighbourhood) * (len(neighbourhood) - 1)
        actual = sum(
            1 for left in neighbourhood for right in neighbourhood
            if left != right and poset.reachable(left, right)
        )
        interval_density = float(getattr(
            profile, "interval_density", actual / possible if possible else 0.0
        ))
        klass = "sparse" if degree <= 1 else "intermediate" if degree <= 3 else "dense"
        topology.append((event_id, klass))
        past_depths.append(past_depth)
        future_depths.append(future_depth)
        connectivities.append(degree)
        interval_densities.append(interval_density)
        measure = float(getattr(event, "measure", 1.0))
        measures.append(measure)
        metadata = getattr(event, "metadata", {}) or {}
        if "confidence" in metadata:
            confidence[event_id] = float(metadata["confidence"])
    n = len(event_ids)
    possible_edges = n * (n - 1) / 2
    density = len(edges) / possible_edges if possible_edges else 0.0
    context = _digest({"events": event_ids, "edges": edges, "profiles": supplied_profiles})
    return fingerprint_from_mapping({
        "ranking": order,
        "survivor_set": event_ids,
        "topology": topology,
        "topology_type": "causal_poset",
        "convergence_depth": max(past_depths, default=0),
        "capacity": sum(measures),
        "confidence_bounds": confidence,
        "composite_scores": {
            "event_count": n,
            "edge_count": len(edges),
            "edge_density": density,
            "max_past_depth": max(past_depths, default=0),
            "max_future_depth": max(future_depths, default=0),
            "mean_local_connectivity": sum(connectivities) / n if n else 0.0,
            "mean_interval_density": sum(interval_densities) / n if n else 0.0,
            "mean_event_measure": sum(measures) / n if n else 0.0,
        },
        "modules": [("causal_poset", "transitive_structure", float(len(edges)), context)],
        "verdict_codes": ["VERDICT_PASS"],
        "metadata": {"edge_count": len(edges), "event_count": n},
    })

def transformer_output_fingerprint(output: Mapping, token_ids=(), config=None):
    """Fingerprint a completed CompactGraphTransformer forward/probabilities result mapping."""
    if not isinstance(output, Mapping):
        raise TypeError("transformer output must be a completed result mapping")
    logits = tuple(float(v) for v in output.get("logits", ()))
    if not logits:
        raise ValueError("transformer output must contain non-empty logits")
    attention = output.get("attention", ())
    probabilities = tuple(float(v) for v in output.get("probabilities", ()))
    if not probabilities:
        maximum = max(logits)
        exps = [math.exp(v - maximum) for v in logits]
        total = sum(exps)
        probabilities = tuple(v / total for v in exps)
    if len(probabilities) != len(logits):
        raise ValueError("probabilities and logits must have matching lengths")
    ranking = tuple(str(i) for i in sorted(range(len(logits)), key=lambda i: (-logits[i], i)))
    tokens = tuple(map(str, token_ids))
    if not tokens:
        tokens = tuple(str(i) for i in range(len(attention[0]) if attention else 0))
    topology = []
    row_entropies = []
    flat_attention = []
    for head_index, head in enumerate(attention):
        for row_index, row in enumerate(head):
            values = tuple(float(v) for v in row)
            flat_attention.extend(values)
            row_entropies.append(-sum(v * math.log2(v) for v in values if v > 0))
            if values:
                target = max(range(len(values)), key=lambda i: (values[i], -i))
                source_id = tokens[row_index] if row_index < len(tokens) else str(row_index)
                topology.append((f"head{head_index}:{source_id}", f"attends:{target}"))
    attention_entropy = sum(row_entropies) / len(row_entropies) if row_entropies else 0.0
    decision_entropy = -sum(v * math.log2(v) for v in probabilities if v > 0)
    hidden = output.get("hidden", ())
    embedding = tuple(float(v) for v in output.get("embedding", ()))
    embedding_norm = math.sqrt(sum(v * v for v in embedding))
    mean_attention = sum(flat_attention) / len(flat_attention) if flat_attention else 0.0
    cfg = config if isinstance(config, Mapping) else {}
    if not cfg and config is not None:
        cfg = {key: getattr(config, key) for key in ("vocab_size", "d_model", "heads", "hidden_size", "max_length", "seed") if hasattr(config, key)}
    return fingerprint_from_mapping({
        "ranking": ranking,
        "survivor_set": tokens or ranking,
        "topology": topology,
        "topology_type": "transformer_attention",
        "convergence_depth": len(hidden),
        "capacity": float(cfg.get("vocab_size", len(logits))),
        "confidence_bounds": {"min_probability": min(probabilities), "max_probability": max(probabilities)},
        "composite_scores": {
            "embedding_l2_norm": embedding_norm,
            "mean_attention_weight": mean_attention,
            "max_logit": max(logits),
            "min_logit": min(logits),
        },
        "entropy_bits": (attention_entropy, decision_entropy),
        "modules": [
            ("multi_head_attention", "forward", mean_attention, _digest(attention)),
            ("feed_forward", "forward", embedding_norm, _digest(hidden)),
        ],
        "verdict_codes": ["VERDICT_PASS"],
        "metadata": {"head_count": len(attention), "token_count": len(tokens), **{f"config_{k}": v for k,v in cfg.items()}},
    })

def mapping_artifact(data: Mapping, *, source="generic"):
    payload = dict(data)
    metadata = dict(payload.get("metadata", {}) or {})
    metadata.setdefault("source", source)
    payload["metadata"] = metadata
    return fingerprint_from_mapping(payload)

def execution_verdict_fingerprint(verdict):
    """Adapt completed engine/robotics verdict objects or mappings.

    Recognizes the repository's AuthorizationDecision (`authorized`) and
    SafetyDecision (`accepted`, `status`) contracts without importing them.
    """
    class_name = type(verdict).__name__
    if isinstance(verdict, Mapping):
        data = dict(verdict)
    else:
        fields = (
            "ranking", "survivor_set", "topology", "topology_type", "convergence_depth",
            "capacity", "confidence_bounds", "composite_scores", "entropy_bits", "modules",
            "verdict_codes", "accepted", "authorized", "status", "failure_code",
            "reason", "reasons", "policy_version", "plan_id", "reservation_id",
        )
        data = {key: getattr(verdict, key) for key in fields if hasattr(verdict, key)}
        data.setdefault("metadata", {})
        data["metadata"] = {
            "source_type": class_name,
            **dict(data["metadata"]),
        }
    raw_codes = data.get("verdict_codes", data.get("verdict", data.get("code", ())))
    if isinstance(raw_codes, str):
        raw_codes = [raw_codes]
    normalized = []
    mapping = {
        "PASS": "VERDICT_PASS", "SUCCEEDED": "VERDICT_PASS",
        "ACCEPTED": "VERDICT_PASS", "AUTHORIZED": "VERDICT_PASS",
        "REJECT": "VERDICT_REJECTED", "REJECTED": "VERDICT_REJECTED",
        "DENIED": "VERDICT_REJECTED",
        "CONVERGENCE_BOUND": "VERDICT_CONVERGENCE_BOUND",
        "SAFETY_VETO": "VERDICT_SAFETY_VETO",
        "PROVIDER_UNAVAILABLE": "VERDICT_PROVIDER_UNAVAILABLE",
        "MODEL_UNAVAILABLE": "VERDICT_PROVIDER_UNAVAILABLE",
    }
    for code in raw_codes or ():
        text = str(getattr(code, "value", code))
        normalized.append(text if text.startswith("VERDICT_") else mapping.get(text.upper(), text))
    if not normalized:
        if data.get("authorized") is not None:
            normalized = ["VERDICT_PASS" if data["authorized"] else "VERDICT_REJECTED"]
        elif data.get("accepted") is not None:
            if data["accepted"]:
                normalized = ["VERDICT_PASS"]
            else:
                normalized = ["VERDICT_SAFETY_VETO" if "safety" in class_name.lower() else "VERDICT_REJECTED"]
        else:
            status = data.get("status")
            status = str(getattr(status, "value", status)).upper() if status is not None else ""
            if status in mapping:
                normalized = [mapping[status]]
            elif status:
                normalized = ["VERDICT_SAFETY_VETO" if status == "REJECTED" and "safety" in class_name.lower()
                              else "VERDICT_REJECTED"]
    failure = str(data.get("failure_code", "")).upper()
    if not normalized and ("PROVIDER" in failure or "MODEL_UNAVAILABLE" in failure):
        normalized = ["VERDICT_PROVIDER_UNAVAILABLE"]
    data["verdict_codes"] = normalized
    metadata = dict(data.get("metadata", {}) or {})
    for field in ("reason", "reasons", "failure_code", "policy_version", "plan_id"):
        if field in data:
            metadata[field] = _stable(data[field])
    metadata.setdefault("source_type", class_name)
    data["metadata"] = metadata
    return mapping_artifact(data, source="execution_verdict")

# Backwards-friendly shorter names.
reasoning_artifact = reasoning_result_fingerprint
causal_poset_artifact = causal_poset_fingerprint
transformer_artifact = transformer_output_fingerprint
execution_verdict_artifact = execution_verdict_fingerprint
