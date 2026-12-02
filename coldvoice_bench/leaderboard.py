import json

from .common import ROOT


def load():
    return json.loads((ROOT / "leaderboard.json").read_text(encoding="utf-8"))


def markdown(board):
    out = ["# ColdVoice-Bench v1 leaderboard", "", board["note"], ""]
    for track, info in board["tracks"].items():
        rows = [r for r in board["rows"] if r["track"] == track]
        out += [f"## {track}", "", info["description"], ""]
        for subset in dict.fromkeys(r["subset"] for r in rows):
            group = [r for r in rows if r["subset"] == subset]
            cols = info["metrics"]
            out += [f"### {subset}", "", "| System | Status | n | " + " | ".join(cols) + " | Source and caveats |",
                    "|---|---|---:|" + "---:|" * len(cols) + "---|"]
            for r in group:
                cells = ["not reported" if r["metrics"].get(c) is None else str(r["metrics"][c]) for c in cols]
                if r["status"] == "pending":
                    cells = ["pending"] * len(cols)
                src = f"{r['source']['report']}, {r['source']['date']}. " if r["source"] else ""
                n = "pending" if r["n"] is None else r["n"]
                out.append(f"| {r['system']} | {r['status']} | {n} | " + " | ".join(cells)
                           + f" | {src}{' '.join(r['caveats'])} |")
            out.append("")
    return "\n".join(out)
