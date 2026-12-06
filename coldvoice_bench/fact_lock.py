"""Deterministic Fact Lock, Anti-Copy (8-gram), Identity-Copy Guard, and Windowed Aggregation."""
from __future__ import annotations

import re
from typing import Any

NUM_RE = re.compile(r"(?<![A-Za-z0-9.])(?:-\$|\$-|-|\$)?\d+(?:,\d{3})*(?:\.\d+)?%?")
URL_DOI_RE = re.compile(r"https?://\S+|10\.\d{4,9}/\S+")
ANTITHESIS_RE = re.compile(
    r"\bnot\s+(?:just\s+|only\s+|simply\s+|merely\s+)?[^.!?\n]{2,50},\s*(?:it'?s|but\s+rather|but)\b",
    re.I,
)
SLOP_RE = re.compile(
    r"\b(?:delve|tapestry|testament|landscape|underscores|pivotal|fostering|beacon|"
    r"game[- ]changer|in conclusion|it'?s worth noting|let'?s dive in)\b",
    re.I,
)


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?", (text or "").casefold())


def extract_numbers(text: str) -> set[str]:
    cleaned = URL_DOI_RE.sub(" ", text or "")
    return set(NUM_RE.findall(cleaned))


def build_ngram_index(texts: list[str], n: int = 8) -> set[tuple[str, ...]]:
    idx: set[tuple[str, ...]] = set()
    for t in texts:
        ws = norm_words(t)
        for i in range(0, max(0, len(ws) - n + 1)):
            idx.add(tuple(ws[i : i + n]))
    return idx


def sliding_windows(text: str, *, window_words: int = 150, stride_words: int = 75) -> list[str]:
    """Split long-form prose into overlapping windows to catch mixed human/AI spans."""
    words = text.split()
    if len(words) <= window_words:
        return [text.strip()] if text.strip() else []
    out: list[str] = []
    pos = 0
    while pos < len(words):
        chunk = words[pos : pos + window_words]
        if len(chunk) >= max(40, window_words // 3) or not out:
            out.append(" ".join(chunk))
        if pos + window_words >= len(words):
            break
        pos += stride_words
    return out


def aggregate_window_votes(
    window_scores: list[dict[str, float]],
    *,
    human_threshold: float = 0.50,
    min_ai_votes_to_flag: int = 2,
) -> dict[str, Any]:
    """Compute Pangram-style mixed-content `WIN_PASS` (zero flagged windows across the whole doc)."""
    flagged = 0
    worst: dict[str, float] = {}
    for ws in window_scores:
        ai_votes = 0
        for det, p_human in ws.items():
            if det not in worst or p_human < worst[det]:
                worst[det] = round(p_human, 4)
            if p_human < human_threshold:
                ai_votes += 1
        if ai_votes >= min_ai_votes_to_flag:
            flagged += 1
    return {
        "n_windows": len(window_scores),
        "flagged_windows": flagged,
        "win_pass": len(window_scores) > 0 and flagged == 0,
        "worst_window_scores": worst,
    }


def evaluate_pair(
    *,
    source_input: str,
    output_text: str,
    train_ngrams: set[tuple[str, ...]] | None = None,
    identity_copy_jaccard_ceiling: float = 0.90,
) -> dict[str, Any]:
    """Evaluate one rewrite/write output on Fact Lock, Anti-Copy, Identity-Copy, and Style Hygiene."""
    src_nums = extract_numbers(source_input)
    out_nums = extract_numbers(output_text)
    missing = sorted(src_nums - out_nums)
    invented = sorted(out_nums - src_nums)

    in_w = norm_words(source_input)
    out_w = norm_words(output_text)
    in_set, out_set = set(in_w), set(out_w)
    jaccard = round(len(in_set & out_set) / max(1, len(in_set | out_set)), 3)
    len_ratio = round(len(out_w) / max(1, len(in_w)), 3)

    copied_8grams = 0
    if train_ngrams and len(out_w) >= 8:
        for i in range(len(out_w) - 7):
            if tuple(out_w[i : i + 8]) in train_ngrams:
                copied_8grams += 1

    em_dashes = output_text.count("—") + output_text.count("--")
    anti = len(ANTITHESIS_RE.findall(output_text))
    slop = len(SLOP_RE.findall(output_text))
    identity_copy = jaccard >= identity_copy_jaccard_ceiling

    fact_lock_pass = len(missing) == 0 and len(invented) == 0
    hygiene_pass = copied_8grams == 0 and not identity_copy and anti == 0 and slop == 0
    return {
        "passed": fact_lock_pass and hygiene_pass,
        "fact_lock_pass": fact_lock_pass,
        "words": len(out_w),
        "len_ratio": len_ratio,
        "jaccard": jaccard,
        "identity_copy_flagged": identity_copy,
        "missing_nums": missing,
        "invented_nums": invented,
        "copied_8grams": copied_8grams,
        "em_dashes": em_dashes,
        "antithesis": anti,
        "slop": slop,
    }


def summarize_arm(arm_name: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = max(1, len(rows))
    tot_w = sum(r["words"] for r in rows)
    tot_em = sum(r["em_dashes"] for r in rows)
    return {
        "arm": arm_name,
        "n": len(rows),
        "all_pass_pct": round(100.0 * sum(1 for r in rows if r["passed"]) / n, 1),
        "fact_lock_pct": round(100.0 * sum(1 for r in rows if r["fact_lock_pass"]) / n, 1),
        "exact_nums_pct": round(100.0 * sum(1 for r in rows if not r["missing_nums"]) / n, 1),
        "zero_invented_pct": round(100.0 * sum(1 for r in rows if not r["invented_nums"]) / n, 1),
        "zero_copied_8grams_pct": round(100.0 * sum(1 for r in rows if r["copied_8grams"] == 0) / n, 1),
        "identity_copy_pct": round(100.0 * sum(1 for r in rows if r["identity_copy_flagged"]) / n, 1),
        "avg_jaccard": round(sum(r["jaccard"] for r in rows) / n, 3),
        "em_per_1k": round(1000.0 * tot_em / max(1, tot_w), 2),
        "antithesis_total": sum(r["antithesis"] for r in rows),
        "slop_total": sum(r["slop"] for r in rows),
    }


def format_comparison_markdown(summaries: list[dict[str, Any]]) -> str:
    header = (
        "| Arm | N | Fact Lock | Exact Nums | 0 Invented | 0 Copied 8g | Identity Copy | Avg Jaccard | Em/1k | Slop | All-Pass |\n"
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    )
    lines = [header]
    for s in summaries:
        lines.append(
            f"| {s['arm']} | {s['n']} | {s['fact_lock_pct']}% | {s['exact_nums_pct']}% | "
            f"{s['zero_invented_pct']}% | {s['zero_copied_8grams_pct']}% | {s['identity_copy_pct']}% | "
            f"{s['avg_jaccard']:.3f} | {s['em_per_1k']:.2f} | {s['slop_total']} | **{s['all_pass_pct']}%** |"
        )
    return "\n".join(lines)
