import hashlib
import json
import re
from functools import lru_cache

from .common import DATA

SLOT = "[slot: missing detail]"
SUPERSCRIPT_DIGITS = str.maketrans("¹²³⁰⁴⁵⁶⁷⁸⁹", "1230456789")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
NUM_RE = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])")
CAP_SEQ_RE = re.compile(r"\b[A-Z][a-zA-Z'\-]*(?:\s+(?:(?:of|the|de|von|van)\s+)?[A-Z][a-zA-Z'\-]*)*")
COMMON_CAPS = {"I", "O", "Mr", "Mrs", "Miss", "Dr", "Sir", "St", "Id", "Ibid", "Cf"}
PARTICLES = ("of", "the", "de", "von", "van")
TRACK = DATA / "voice_public_v1"


@lru_cache(maxsize=1)
def lower_vocab():
    return frozenset((TRACK / "lower_vocab.txt").read_text(encoding="utf-8").split())


@lru_cache(maxsize=None)
def train_grams(author):
    return frozenset(json.loads((TRACK / "copy8_hashes.json").read_text(encoding="utf-8"))[author])


def words(text):
    return WORD_RE.findall(text)


def norm_num(n):
    return n.replace(",", "").rstrip(".")


def _common(tok):
    return tok in COMMON_CAPS or tok.lower() in lower_vocab()


def extract_specifics(text):
    nums = sorted({norm_num(m.group(0)) for m in NUM_RE.finditer(text)})
    ents = set()
    for m in CAP_SEQ_RE.finditer(text):
        toks = m.group(0).split()
        while toks and (_common(toks[0]) or toks[0] in PARTICLES):
            toks = toks[1:]
        while toks and (_common(toks[-1]) or toks[-1] in PARTICLES):
            toks = toks[:-1]
        if toks and len(" ".join(toks)) >= 2:
            ents.add(" ".join(toks))
    return nums + sorted(ents)


def present(spec, text_low, text_nums):
    if NUM_RE.fullmatch(spec) or spec.replace(".", "").isdigit():
        return norm_num(spec) in text_nums
    return spec.lower() in text_low


def specifics_score(output, brief, required):
    output = output.replace(SLOT, " ").translate(SUPERSCRIPT_DIGITS)
    found = extract_specifics(output)
    brief_nums = {norm_num(m.group(0)) for m in NUM_RE.finditer(brief)}
    output_nums = {s for s in found if NUM_RE.fullmatch(s)}
    invented = [s for s in found if not present(s, brief.lower(), brief_nums)]
    covered = [s for s in required if present(s, output.lower(), output_nums)]
    return {"n_specifics": len(found), "invented": invented,
            "facts_pass": not invented and len(covered) == len(required)}


def hash_gram(gram):
    return hashlib.sha256(" ".join(gram).encode()).hexdigest()[:16]


def gram_hashes(text):
    toks = [w.lower() for w in words(text)]
    return {hash_gram(toks[i:i + 8]) for i in range(len(toks) - 7)}


def copies_training_text(text, author):
    return not gram_hashes(text).isdisjoint(train_grams(author))
