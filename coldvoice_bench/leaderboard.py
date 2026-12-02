import json

from .common import ROOT


def load():
    return json.loads((ROOT / "leaderboard.json").read_text(encoding="utf-8"))


def table(rows, columns, *, sources=False):
    headers = ["System", "Status", "n", *columns]
    alignment = ["---", "---", "---:", *(["---:"] * len(columns))]
    if sources:
        headers.append("Source and caveats")
        alignment.append("---")
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(alignment) + "|"]
    for row in rows:
        pending = row["status"] == "pending"
        fields = [row["system"], row["status"], "pending" if pending else str(row["n"])]
        for column in columns:
            value = row["metrics"].get(column)
            if pending:
                fields.append("pending")
            elif value is None:
                fields.append("not reported")
            elif column == "length_ratio":
                fields.append(f"{value:.3f}")
            else:
                fields.append(str(value))
        if sources:
            source = row["source"]
            citation = f"{source['report']}, {source['date']}. " if source else ""
            fields.append(citation + " ".join(row["caveats"]))
        out.append("| " + " | ".join(fields) + " |")
    return out + [""]


def markdown(board):
    version = board["version"].rsplit(".", 1)[0]
    out = [f"# ColdVoice-Bench v{version} leaderboard", "", board["note"], ""]
    exam = board["sealed_exam"]
    out += [f"## Sealed exam ({exam['date']})", "", exam["description"], ""]
    out += table(exam["rows"], exam["metrics"])
    out += ["### Sealed exam detector results and TRUE-pub composite", ""]
    out += table(exam["rows"], exam["detector_metrics"])
    out += exam["caveats"] + ["", f"[Sealed exam receipt]({exam['receipt']})", ""]
    for track, info in board["tracks"].items():
        rows = [r for r in board["rows"] if r["track"] == track]
        out += [f"## {track}", "", info["description"], ""]
        detectors = info.get("detector_metrics", [])
        columns = [name for name in info["metrics"] if name not in detectors]
        for subset in dict.fromkeys(r["subset"] for r in rows):
            group = [r for r in rows if r["subset"] == subset]
            out += [f"### {subset}", ""]
            out += table(group, columns, sources=True)
            if detectors:
                out += [f"#### {subset} detector results and composites", ""]
                out += table(group, detectors)
    return "\n".join(out)
