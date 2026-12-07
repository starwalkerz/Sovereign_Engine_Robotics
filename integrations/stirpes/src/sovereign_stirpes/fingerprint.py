"""Canonical fingerprint construction and stable hashing."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import asdict
import hashlib
import json
import math
from .contracts import Fingerprint, VERDICT_CODES

def _six(value: float) -> float:
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("fingerprint numeric values must be finite")
    return round(value, 6)

def _pairs(value):
    if isinstance(value, Mapping):
        value = value.items()
    return tuple(sorted((str(k), _six(v)) for k, v in value))

def fingerprint_from_mapping(data: Mapping) -> Fingerprint:
    entropy = data.get("entropy_bits", (
        data.get("attention_entropy", 0.0),
        data.get("decision_entropy", 0.0),
    ))
    if len(entropy) != 2:
        raise ValueError("entropy_bits must contain attention and decision entropy")
    topology = data.get("topology", data.get("topology_classes", ()))
    if isinstance(topology, Mapping):
        topology = topology.items()
    module_rows = []
    modules = data.get("modules", ())
    if isinstance(modules, Mapping):
        modules = (
            dict(module_name=name, **(value if isinstance(value, Mapping) else {"weight": value}))
            for name, value in modules.items()
        )
    for item in modules:
        if isinstance(item, Mapping):
            module_rows.append((
                str(item.get("module_name", item.get("name", ""))),
                str(item.get("phase", "")),
                _six(item.get("weight_or_multiplier", item.get("weight", item.get("multiplier", 1.0)))),
                str(item.get("context_hash", "")),
            ))
        else:
            name, phase, weight, context_hash = item
            module_rows.append((str(name), str(phase), _six(weight), str(context_hash)))
    verdicts = tuple(sorted(set(map(str, data.get("verdict_codes", data.get("verdicts", ()))))))
    unknown = set(verdicts) - VERDICT_CODES
    if unknown:
        raise ValueError(f"unknown verdict codes: {sorted(unknown)}")
    ranking = tuple(map(str, data.get("ranking", ())))
    survivor_set = tuple(sorted(set(map(str, data.get("survivor_set", ())))))
    return Fingerprint(
        ranking=ranking,
        survivor_set=survivor_set,
        topology=tuple(sorted((str(k), str(v)) for k, v in topology)),
        topology_type=str(data.get("topology_type", "unspecified")),
        convergence_depth=int(data.get("convergence_depth", 0)),
        capacity=None if data.get("capacity") is None else _six(data["capacity"]),
        confidence_bounds=_pairs(data.get("confidence_bounds", ())),
        composite_scores=_pairs(data.get("composite_scores", ())),
        entropy_bits=(_six(entropy[0]), _six(entropy[1])),
        modules=tuple(sorted(module_rows)),
        verdict_codes=verdicts,
        metadata=tuple(sorted(
            (str(k), str(v))
            for k, v in (
                (data.get("metadata", {}) or {}).items()
                if isinstance(data.get("metadata", {}) or {}, Mapping)
                else (data.get("metadata", {}) or ())
            )
        )),
    )

def canonical_form(fingerprint: Fingerprint) -> bytes:
    obj = asdict(fingerprint)
    obj["survivor_set"] = sorted(set(obj["survivor_set"]))
    obj["topology"] = sorted([list(item) for item in obj["topology"]])
    for key in ("confidence_bounds", "composite_scores"):
        obj[key] = [[str(k), _six(v)] for k, v in sorted(obj[key])]
    obj["entropy_bits"] = [_six(v) for v in obj["entropy_bits"]]
    if obj["capacity"] is not None:
        obj["capacity"] = _six(obj["capacity"])
    obj["modules"] = sorted([[n, p, _six(w), h] for n, p, w, h in obj["modules"]])
    obj["verdict_codes"] = sorted(set(obj["verdict_codes"]))
    obj["metadata"] = sorted([list(item) for item in obj["metadata"]])
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")

def class_hash(fingerprint: Fingerprint) -> str:
    return hashlib.sha256(canonical_form(fingerprint)).hexdigest()
