"""G1 adaptive discriminator. Needs numpy, scipy, scikit-learn, torch and transformers."""
import argparse
import json
import random
import statistics

from .common import DATA, BenchError, load_jsonl, output_texts

EMBED_REPO = "intfloat/e5-large-v2"
CHUNK_WORDS = 128
TRACK = DATA / "voice_public_v1"


def chunks(text):
    ws = text.split()
    out = [" ".join(ws[i:i + CHUNK_WORDS]) for i in range(0, len(ws), CHUNK_WORDS)]
    if len(out) > 1 and len(out[-1].split()) < 40:
        out = out[:-1]
    return out or [text or "."]


class Embedder:
    def __init__(self):
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.tok = AutoTokenizer.from_pretrained(EMBED_REPO)
        self.model = AutoModel.from_pretrained(EMBED_REPO, dtype=dtype).to(self.device).eval()
        self.cache = {}

    def __call__(self, texts):
        import numpy as np
        import torch
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache]
        for b in range(0, len(todo), 64):
            batch = todo[b:b + 64]
            enc = self.tok(["query: " + t for t in batch], padding=True, truncation=True, max_length=256,
                           return_tensors="pt").to(self.device)
            with torch.inference_mode():
                h = self.model(**enc).last_hidden_state
            m = enc["attention_mask"].unsqueeze(-1)
            v = torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=-1).float().cpu().numpy()
            self.cache.update(zip(batch, v, strict=True))
        return np.stack([self.cache[t] for t in texts])


def g1_auroc(pos, neg, gpos, gneg, emb, seeds=(0, 1, 2, 3, 4)):
    import numpy as np
    from scipy.sparse import hstack
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold
    docs = [(t, 1, g) for t, g in zip(pos, gpos, strict=True)] + [(t, 0, g) for t, g in zip(neg, gneg, strict=True)]
    C, Y, G, D = [], [], [], []
    for d, (t, y, g) in enumerate(docs):
        for c in chunks(t):
            C.append(c)
            Y.append(y)
            G.append(g)
            D.append(d)
    Y, D = np.array(Y), np.array(D)
    E = emb(C)
    ydoc = np.array([y for _, y, _ in docs])
    results = []
    for seed in seeds:
        p_t, p_e = np.zeros(len(C)), np.zeros(len(C))
        for tr, te in StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed).split(C, Y, G):
            vw = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=40000)
            vc = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True, max_features=60000)
            Xtr = hstack([vw.fit_transform([C[i] for i in tr]), vc.fit_transform([C[i] for i in tr])]).tocsr()
            Xte = hstack([vw.transform([C[i] for i in te]), vc.transform([C[i] for i in te])]).tocsr()
            p_t[te] = LogisticRegression(C=4.0, max_iter=3000).fit(Xtr, Y[tr]).predict_proba(Xte)[:, 1]
            p_e[te] = LogisticRegression(C=1.0, max_iter=3000).fit(E[tr], Y[tr]).predict_proba(E[te])[:, 1]
        p = (p_t + p_e) / 2
        results.append(roc_auc_score(ydoc, [p[D == d].mean() for d in range(len(docs))]))
    return round(float(np.mean(results)), 4)


def run(outputs, stock, emb):
    inputs = {r["id"]: r for r in load_jsonl(TRACK / "inputs.jsonl")}
    model, control = output_texts(outputs, inputs), output_texts(stock, inputs)
    refs = {r["id"]: r for r in load_jsonl(TRACK / "references.jsonl") if r["text"] is not None}
    empty = [i for i in refs if not model[i].strip() or not control[i].strip()]
    if empty:
        raise BenchError(f"g1: {len(empty)} briefs lack a model or stock output, first: {empty[0]}")
    rng = random.Random(7)
    out = {}
    for author in dict.fromkeys(r["author"] for r in inputs.values()):
        ids = [i for i in refs if inputs[i]["author"] == author]
        human = [refs[i]["text"] for i in ids]
        halves = []
        for k in range(10):
            order = list(range(len(ids)))
            rng.shuffle(order)
            a, b = order[:len(ids) // 2], order[len(ids) // 2:]
            halves.append(g1_auroc([human[i] for i in a], [human[i] for i in b],
                                   [ids[i] for i in a], [ids[i] for i in b], emb, seeds=(k,)))
        out[author] = {
            "auroc": g1_auroc([model[i] for i in ids], human, ids, ids, emb),
            "power_a": g1_auroc([control[i] for i in ids], human, ids, ids, emb),
            "power_b": round(statistics.mean(halves), 4),
            "n_per_side": len(ids),
        }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="python3 -m coldvoice_bench.g1")
    ap.add_argument("--outputs", required=True)
    ap.add_argument("--stock-outputs", required=True)
    a = ap.parse_args()
    print(json.dumps(run(a.outputs, a.stock_outputs, Embedder()), indent=2))
