"""Fit per-author text shape profiles and score structural cadence."""

import re
from collections import Counter

from .common import BenchError, is_number

HARD = ("chars", "gaps", "para_mean")
SOFT = ("words", "whitespace_ratio")
MIN_SPREAD = {"chars": 10.0, "gaps": 0.5, "para_mean": 10.0, "words": 2.0, "whitespace_ratio": 0.01}
BANDS = ("p05", "p10", "p25", "p50", "p75", "p90", "p95")
PARA_SPLIT = re.compile(r"\n[ \t]*\n+")


def metrics(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    paragraphs = [part.strip() for part in PARA_SPLIT.split(text) if part.strip()]
    lengths = [len(part) for part in paragraphs]
    return {
        "chars": len(text),
        "words": len(text.split()),
        "gaps": max(len(paragraphs) - 1, 0),
        "paragraphs": len(paragraphs),
        "para_mean": sum(lengths) / len(lengths) if lengths else 0.0,
        "whitespace_ratio": sum(char.isspace() for char in text) / len(text) if text else 0.0,
    }, lengths


def distribution(values):
    ordered = sorted(values)
    result = {}
    for band in BANDS:
        pos = int(band[1:]) / 100 * (len(ordered) - 1)
        lo = int(pos)
        hi = min(lo + 1, len(ordered) - 1)
        result[band] = round(ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo), 4)
    return {**result, "min": ordered[0], "max": ordered[-1], "mean": round(sum(ordered) / len(ordered), 4)}


def fit_profiles(rows, forbidden_ids):
    groups = {}
    train_ids = set()
    for row in rows:
        doc_id, author, fmt = (row.get(key) for key in ("id", "author", "format"))
        if not all(isinstance(value, str) and value.strip() for value in (doc_id, author, fmt)):
            raise BenchError("training rows require non-empty strings for id, author and format")
        if doc_id in forbidden_ids or doc_id.split("#", 1)[0] in forbidden_ids:
            raise BenchError(f"holdout/eval doc in training rows: {doc_id!r}")
        if doc_id in train_ids:
            raise BenchError(f"duplicate training id: {doc_id!r}")
        train_ids.add(doc_id)
        text = row.get("text")
        if not isinstance(text, str):
            raise BenchError(f"training text must be a string for {doc_id!r}")
        group = groups.setdefault((author, fmt), [])
        if text.strip():
            group.append(metrics(text))
    if not groups:
        raise BenchError("training rows are empty")
    profiles = {}
    for (author, fmt), measured in sorted(groups.items()):
        if len(measured) < 5:
            raise BenchError(f"{author!r} / {fmt!r} needs at least 5 non-empty training docs")
        gaps = Counter(row["gaps"] for row, _ in measured)
        stats = {name: distribution([row[name] for row, _ in measured]) for name in HARD + SOFT + ("paragraphs",)}
        stats["para_len_pooled"] = distribution([length for _, lengths in measured for length in lengths])
        profile = {
            "n_docs": len(measured),
            "single_block_prob": round(gaps[0] / len(measured), 4),
            "gap_count_dist": {str(count): round(n / len(measured), 4) for count, n in sorted(gaps.items())},
            "stats": stats,
        }
        profiles.setdefault(author, {"profile_version": 1, "author": author, "formats": {}})
        profiles[author]["formats"][fmt] = profile
    return profiles


def format_profile(profiles, author, fmt):
    if not isinstance(profiles, dict):
        raise BenchError("profiles must be a JSON object")
    if author not in profiles:
        return None
    profile = profiles[author]
    if not isinstance(profile, dict) or not isinstance(profile.get("formats"), dict):
        raise BenchError(f"invalid shape profile for {author!r}")
    if fmt not in profile["formats"]:
        return None
    try:
        stats = profile["formats"][fmt]["stats"]
        for name in HARD + SOFT:
            points = [stats[name][band] for band in BANDS]
            if not all(is_number(value) and value >= 0 for value in points) or points != sorted(points):
                raise ValueError
        if stats["chars"]["p50"] == 0:
            raise ValueError
    except (KeyError, OverflowError, TypeError, ValueError):
        raise BenchError(f"invalid shape profile for {author!r} / {fmt!r}") from None
    return stats


def score_candidate(text, stats):
    if not isinstance(text, str):
        raise BenchError("draft text must be a string")
    measured, _ = metrics(text)
    result = {"pass": False, "score": 0.0, "length_ratio": None, "metrics": measured,
              "ai_text_classifiers_used": []}
    if stats is None:
        return {**result, "status": "INCOMPLETE",
                "violations": [{"metric": "profile", "code": "no_profile_for_format", "severity": "hard"}]}
    result["length_ratio"] = round(measured["chars"] / stats["chars"]["p50"], 3)
    if measured["chars"] == 0:
        return {**result, "status": "FAIL",
                "violations": [{"metric": "chars", "code": "empty", "severity": "hard"}]}
    violations, distances = [], []
    for name in HARD + SOFT:
        dist = stats[name]
        value = round(measured[name], 4)
        lo, hi, median = dist["p05"], dist["p95"], dist["p50"]
        spread = max((dist["p90"] - dist["p10"]) / 2, MIN_SPREAD[name])
        distances.append(abs(value - median) / spread)
        if value < lo or value > hi:
            violations.append({
                "metric": name,
                "code": f"{name}_too_{'high' if value > hi else 'low'}",
                "value": value,
                "band": [lo, hi],
                "author_median": median,
                "ratio_to_median": round(value / median, 3) if median else None,
                "severity": "hard" if name in HARD else "soft",
            })
    passed = all(violation["severity"] == "soft" for violation in violations)
    return {**result, "pass": passed, "status": "PASS" if passed else "FAIL",
            "score": round(1 / (1 + sum(distances) / len(distances)), 6), "violations": violations}
