"""Deterministic anomaly classification over KAIROS residual reports."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.kairos.residuals import ResidualReport


class AnomalySeverity(StrEnum):
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    INSUFFICIENT_DATA = "insufficient_data"


@dataclass(frozen=True, slots=True)
class AnomalyFinding:
    channel: str
    severity: AnomalySeverity
    residual: float
    z_score: float | None
    reason: str


@dataclass(frozen=True, slots=True)
class AnomalyReport:
    cycle_id: str
    timestamp: float
    severity: AnomalySeverity
    findings: Mapping[str, AnomalyFinding]
    missing_channels: tuple[str, ...]
    unexpected_channels: tuple[str, ...]


class AnomalyDetector:
    """Classify phase-conditioned residuals; never issues control actions."""

    def __init__(
        self,
        *,
        warning_z: float = 3.0,
        critical_z: float = 5.0,
        absolute_limits: Mapping[str, float] | None = None,
        require_all_channels: bool = True,
    ) -> None:
        if not math.isfinite(warning_z) or warning_z <= 0:
            raise ValueError("warning_z must be finite and positive")
        if not math.isfinite(critical_z) or critical_z <= warning_z:
            raise ValueError("critical_z must be finite and greater than warning_z")
        limits = dict(absolute_limits or {})
        if any(not name.strip() or not math.isfinite(limit) or limit <= 0 for name, limit in limits.items()):
            raise ValueError("absolute limits must have non-empty names and positive finite values")
        self.warning_z = warning_z
        self.critical_z = critical_z
        self.absolute_limits = MappingProxyType(limits)
        self.require_all_channels = require_all_channels

    def evaluate(self, report: ResidualReport) -> AnomalyReport:
        if self.require_all_channels and (report.missing_channels or not report.channels):
            return AnomalyReport(
                report.cycle_id,
                report.timestamp,
                AnomalySeverity.INSUFFICIENT_DATA,
                MappingProxyType({}),
                report.missing_channels,
                report.unexpected_channels,
            )
        findings: dict[str, AnomalyFinding] = {}
        for name, residual in report.channels.items():
            absolute_limit = self.absolute_limits.get(name)
            absolute_exceeded = absolute_limit is not None and abs(residual.residual) > absolute_limit
            zero_variance_deviation = (
                residual.standard_deviation <= 1e-12
                and abs(residual.residual) > 1e-12
            )
            z = abs(residual.z_score) if residual.z_score is not None else None
            if (
                absolute_exceeded
                or zero_variance_deviation
                or (z is not None and z >= self.critical_z - 1e-12)
            ):
                severity = AnomalySeverity.CRITICAL
                if absolute_exceeded:
                    reason = "absolute residual limit exceeded"
                elif zero_variance_deviation:
                    reason = "deviation from a zero-variance baseline"
                else:
                    reason = "critical standardized residual"
            elif z is not None and z >= self.warning_z - 1e-12:
                severity = AnomalySeverity.WARNING
                reason = "warning standardized residual"
            elif z is None and absolute_exceeded:
                severity = AnomalySeverity.CRITICAL
                reason = "absolute residual limit exceeded"
            else:
                severity = AnomalySeverity.NORMAL
                reason = "within configured residual limits"
            findings[name] = AnomalyFinding(
                channel=name,
                severity=severity,
                residual=residual.residual,
                z_score=residual.z_score,
                reason=reason,
            )
        severities = {finding.severity for finding in findings.values()}
        overall = (
            AnomalySeverity.CRITICAL
            if AnomalySeverity.CRITICAL in severities
            else AnomalySeverity.WARNING
            if AnomalySeverity.WARNING in severities
            else AnomalySeverity.NORMAL
        )
        if not findings:
            overall = AnomalySeverity.INSUFFICIENT_DATA
        return AnomalyReport(
            cycle_id=report.cycle_id,
            timestamp=report.timestamp,
            severity=overall,
            findings=MappingProxyType(findings),
            missing_channels=report.missing_channels,
            unexpected_channels=report.unexpected_channels,
        )
