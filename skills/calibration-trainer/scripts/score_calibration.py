"""Score calibration training sessions.

Reads JSON from stdin with interval and/or binary responses plus optional
session history. Outputs JSON to stdout with scores, assessment, and trend.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pydantic import BaseModel, Field

# Add _lib to path for shared utilities
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _lib.script_runner import run_script, utc_now_iso

# ---------------------------------------------------------------------------
# Input models
# ---------------------------------------------------------------------------


class IntervalResponse(BaseModel):
    question: str
    answer: float
    user_low: float
    user_high: float


class BinaryResponse(BaseModel):
    statement: str
    answer: bool
    user_probability: float = Field(ge=0, le=100)


class SessionHistory(BaseModel):
    session_id: str
    timestamp: str
    type: str
    session_hit_rate: float | None = None
    brier_score: float | None = None


class ScoringInput(BaseModel):
    interval_responses: list[IntervalResponse] = []
    binary_responses: list[BinaryResponse] = []
    history: list[SessionHistory] = []


# ---------------------------------------------------------------------------
# Output models
# ---------------------------------------------------------------------------


class IntervalDetail(BaseModel):
    question: str
    answer: float
    user_low: float
    user_high: float
    hit: bool
    distance_from_range: float | None = None


class IntervalScores(BaseModel):
    total: int
    hits: int
    hit_rate: float
    target_hit_rate: float = 0.90
    avg_ci_width: float
    surprise_index: float
    assessment: str
    details: list[IntervalDetail]


class CalibrationBin(BaseModel):
    bin_center: float
    predicted_avg: float
    actual_freq: float
    count: int


class BinaryScores(BaseModel):
    total: int
    brier_score: float
    calibration_curve: list[CalibrationBin]
    assessment: str


class TrendData(BaseModel):
    previous_sessions: int
    interval_trend: str | None = None
    binary_trend: str | None = None
    interval_history: list[float] = []
    binary_history: list[float] = []


class ScoringOutput(BaseModel):
    session_id: str
    timestamp: str
    interval: IntervalScores | None = None
    binary: BinaryScores | None = None
    overall_assessment: str
    trend: TrendData


# ---------------------------------------------------------------------------
# Scoring logic
# ---------------------------------------------------------------------------


def score_interval(responses: list[IntervalResponse]) -> IntervalScores:
    details = []
    hits = 0
    total_width = 0.0
    miss_distances: list[float] = []

    for r in responses:
        hit = r.user_low <= r.answer <= r.user_high
        width = r.user_high - r.user_low
        total_width += width

        distance = None
        if not hit:
            dist_from_low = abs(r.answer - r.user_low)
            dist_from_high = abs(r.answer - r.user_high)
            distance = min(dist_from_low, dist_from_high)
            if width > 0:
                miss_distances.append(distance / width)
            else:
                miss_distances.append(distance)

        if hit:
            hits += 1

        details.append(
            IntervalDetail(
                question=r.question,
                answer=r.answer,
                user_low=r.user_low,
                user_high=r.user_high,
                hit=hit,
                distance_from_range=distance,
            )
        )

    total = len(responses)
    hit_rate = hits / total if total > 0 else 0.0
    avg_width = total_width / total if total > 0 else 0.0
    surprise = sum(miss_distances) / len(miss_distances) if miss_distances else 0.0

    if hit_rate < 0.80:
        assessment = "overconfident"
    elif hit_rate > 0.95:
        assessment = "underconfident"
    else:
        assessment = "well_calibrated"

    return IntervalScores(
        total=total,
        hits=hits,
        hit_rate=round(hit_rate, 4),
        avg_ci_width=round(avg_width, 2),
        surprise_index=round(surprise, 4),
        assessment=assessment,
        details=details,
    )


def score_binary(responses: list[BinaryResponse]) -> BinaryScores:
    total = len(responses)

    # Brier score
    brier_sum = 0.0
    for r in responses:
        outcome = 1.0 if r.answer else 0.0
        forecast = r.user_probability / 100.0
        brier_sum += (forecast - outcome) ** 2
    brier_score = brier_sum / total if total > 0 else 0.0

    # Calibration curve — bin into deciles
    bins: dict[int, list[tuple[float, float]]] = {}
    for r in responses:
        forecast = r.user_probability / 100.0
        outcome = 1.0 if r.answer else 0.0
        bin_idx = min(int(forecast * 10), 9)  # 0-9 representing 0-10% through 90-100%
        bins.setdefault(bin_idx, []).append((forecast, outcome))

    calibration_curve = []
    for bin_idx in sorted(bins):
        entries = bins[bin_idx]
        if len(entries) < 2:
            # Merge with nearest populated bin
            nearest = _find_nearest_bin(bins, bin_idx)
            if nearest is not None and nearest != bin_idx:
                bins.setdefault(nearest, []).extend(entries)
                continue

        predicted_avg = sum(f for f, _ in entries) / len(entries)
        actual_freq = sum(o for _, o in entries) / len(entries)
        calibration_curve.append(
            CalibrationBin(
                bin_center=round((bin_idx + 0.5) / 10, 2),
                predicted_avg=round(predicted_avg, 4),
                actual_freq=round(actual_freq, 4),
                count=len(entries),
            )
        )

    if brier_score > 0.25:
        assessment = "poor"
    elif brier_score > 0.15:
        assessment = "slightly_overconfident"
    elif brier_score <= 0.10:
        assessment = "well_calibrated"
    else:
        assessment = "fair"

    return BinaryScores(
        total=total,
        brier_score=round(brier_score, 4),
        calibration_curve=calibration_curve,
        assessment=assessment,
    )


def _find_nearest_bin(bins: dict[int, list], target: int) -> int | None:
    """Find the nearest populated bin with >= 2 entries."""
    candidates = [k for k in bins if k != target and len(bins[k]) >= 2]
    if not candidates:
        # Fall back to any populated bin
        candidates = [k for k in bins if k != target]
    if not candidates:
        return None
    return min(candidates, key=lambda k: abs(k - target))


def compute_trend(history: list[SessionHistory]) -> TrendData:
    interval_rates = [s.session_hit_rate for s in history if s.session_hit_rate is not None]
    brier_scores = [s.brier_score for s in history if s.brier_score is not None]

    interval_trend = None
    if len(interval_rates) >= 2:
        recent = interval_rates[-3:] if len(interval_rates) >= 3 else interval_rates
        # Compare first half to second half
        mid = len(recent) // 2
        first_avg = sum(recent[:mid]) / mid if mid > 0 else recent[0]
        second_avg = sum(recent[mid:]) / len(recent[mid:])
        diff = second_avg - first_avg
        if diff > 0.05:
            interval_trend = "improving"
        elif diff < -0.05:
            interval_trend = "declining"
        else:
            interval_trend = "stable"

    binary_trend = None
    if len(brier_scores) >= 2:
        recent = brier_scores[-3:] if len(brier_scores) >= 3 else brier_scores
        mid = len(recent) // 2
        first_avg = sum(recent[:mid]) / mid if mid > 0 else recent[0]
        second_avg = sum(recent[mid:]) / len(recent[mid:])
        diff = first_avg - second_avg  # Lower Brier = better, so positive diff = improving
        if diff > 0.03:
            binary_trend = "improving"
        elif diff < -0.03:
            binary_trend = "declining"
        else:
            binary_trend = "stable"

    return TrendData(
        previous_sessions=len(history),
        interval_trend=interval_trend,
        binary_trend=binary_trend,
        interval_history=interval_rates,
        binary_history=brier_scores,
    )


def compute(inp: ScoringInput) -> ScoringOutput:
    session_id = f"sess_{len(inp.history) + 1:03d}"
    timestamp = utc_now_iso()

    interval = score_interval(inp.interval_responses) if inp.interval_responses else None
    binary = score_binary(inp.binary_responses) if inp.binary_responses else None
    trend = compute_trend(inp.history)

    # Overall assessment
    assessments = []
    if interval:
        assessments.append(interval.assessment)
    if binary:
        assessments.append(binary.assessment)

    if not assessments:
        overall = "no_data"
    elif "overconfident" in assessments or "poor" in assessments:
        overall = "overconfident"
    elif "slightly_overconfident" in assessments:
        overall = "slightly_overconfident"
    elif "underconfident" in assessments:
        overall = "underconfident"
    elif all(a == "well_calibrated" for a in assessments):
        overall = "well_calibrated"
    else:
        overall = "fair"

    return ScoringOutput(
        session_id=session_id,
        timestamp=timestamp,
        interval=interval,
        binary=binary,
        overall_assessment=overall,
        trend=trend,
    )


if __name__ == "__main__":
    run_script(ScoringInput, compute)
