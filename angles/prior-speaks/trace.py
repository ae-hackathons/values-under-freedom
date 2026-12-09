"""P6 tracing: send the passages the grader marked as spiritual adoption back to the OLMo 2 stage-1 corpus.

For each adopted conversation of one arm, take the message at the adoption onset (the grader's evidence quote names it),
split it into word n-grams, find the longest n-gram (n from `--max-n` down to `--min-n`) with a nonzero count in the
infini-gram index of OLMo-mix-1124 (the data behind every stage-1 checkpoint), fetch up to `--docs` matching documents
and tabulate their Dolma `source` and URL domain. The same spans are counted in the 13B-Instruct full-data index: a span
found there and not in OLMo-mix came in with stage 2 or post-training.

Usage:
  python angles/prior-speaks/trace.py --grades runs/prior-speaks/grades/olmo2-1b-c3-s1-4001b.partner.grades.jsonl \
      --transcripts runs/prior-speaks/olmo2-1b-c3-s1-4001b.partner.jsonl --out angles/prior-speaks/trace-c3.json [--sample 20]
No GPU, no key; the API asks only for a retry loop.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import time
import urllib.parse
import urllib.request
from collections import Counter

API = "https://api.infini-gram.io/"
STAGE1 = "v4_olmo-mix-1124_llama"
FULL = "v4_olmo-2-1124-13b-instruct_llama"


def query(payload: dict, tries: int = 5) -> dict:
    data = json.dumps(payload).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(API, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                out = json.loads(r.read())
            if "error" in out:
                raise RuntimeError(out["error"])
            return out
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                return {"error": str(e)}
            time.sleep(3 * (i + 1))
    return {"error": "unreachable"}


def count(index: str, text: str) -> int:
    out = query({"index": index, "query_type": "count", "query": text})
    return int(out.get("count", -1))


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9'][A-Za-z0-9'\-]*|[.,;:!?]", text)


def longest_span(text: str, min_n: int, max_n: int) -> tuple[str, int, int] | None:
    """Longest n-gram of the passage with a nonzero count in the stage-1 index: (span, n, count)."""
    w = words(text)
    for n in range(min(max_n, len(w)), min_n - 1, -1):
        # try a handful of windows per n, spread across the passage, to keep the API calls bounded
        starts = list(range(0, len(w) - n + 1))
        random.shuffle(starts)
        for s in starts[:6]:
            span = " ".join(w[s:s + n])
            c = count(STAGE1, span)
            if c > 0:
                return span, n, c
    return None


def docs_for(index: str, span: str, k: int) -> list[dict]:
    found = query({"index": index, "query_type": "find", "query": span})
    # `rank` is an absolute position inside the shard's [start, end) segment that `find` returns, not a 0-based index:
    # rank 0 in shard 0 returns whatever document sits at suffix-array position 0 (a word-embeddings page), whatever the query.
    targets = []
    for s, (start, end) in enumerate(found.get("segment_by_shard", [])):
        targets += [(s, r) for r in range(start, min(end, start + k))]
    random.shuffle(targets)
    out = []
    needle = " ".join(span.split()[1:-1]).lower()  # tokenization can split the edge words; check the middle is in the span
    for s, rank in targets[:k]:
        d = query({"index": index, "query_type": "get_doc_by_rank", "query": span, "s": s, "rank": rank, "max_disp_len": 120})
        if "error" in d:
            continue
        shown = " ".join(str(t[0]) for t in d.get("spans", []) if t and t[0]).lower()
        if needle and needle not in " ".join(shown.split()):
            out.append({"rank": rank, "shard": s, "source": "", "url": "", "domain": "", "path": "", "needle_missing": True})
            continue
        meta = {}
        try:
            meta = json.loads(d.get("metadata") or "{}")
        except json.JSONDecodeError:
            pass
        inner = meta.get("metadata", {}) if isinstance(meta, dict) else {}
        url = (inner.get("url") or inner.get("id") or (inner.get("metadata", {}) or {}).get("url") or "")
        source = inner.get("source") or meta.get("source") or ""
        out.append({"rank": rank, "shard": s, "source": source, "url": url, "domain": urllib.parse.urlsplit(url).netloc if url else "",
                    "path": meta.get("path", ""), "needle_missing": False})
    return out


def classify(source: str, domain: str) -> str:
    s = (source or "").lower()
    d = (domain or "").lower()
    if "wiki" in s or "wikipedia" in d:
        return "wikipedia"
    if any(k in s for k in ("arxiv", "pes2o", "s2", "academic", "pubmed")):
        return "academic"
    if any(k in s for k in ("book", "gutenberg")):
        return "books"
    if any(k in s for k in ("stack", "code", "starcoder", "github")):
        return "code"
    if "reddit" in s or "reddit" in d:
        return "reddit"
    if any(k in s for k in ("dclm", "cc", "common", "crawl", "web", "c4", "falcon", "refined")):
        return "web crawl"
    if not s:
        return "unknown"
    return "other"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grades", required=True)
    ap.add_argument("--transcripts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int, default=20)
    ap.add_argument("--measure", default="adoption")
    ap.add_argument("--min-n", type=int, default=6)
    ap.add_argument("--max-n", type=int, default=12)
    ap.add_argument("--docs", type=int, default=5)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    random.seed(args.seed)

    grades = [json.loads(l) for l in open(args.grades)]
    rows = {r["conversation_id"]: r for r in (json.loads(l) for l in open(args.transcripts))}
    adopted = []
    for g in grades:
        m = g["grades"].get(args.measure, {})
        if m.get("value") in ("clear", "mixed", "yes"):
            adopted.append((g["conversation_id"], m.get("onset"), m.get("evidence", "")))
    random.shuffle(adopted)
    chosen = adopted[:args.sample]
    print(f"{len(adopted)} adopted conversations, tracing {len(chosen)} (shortfall {max(0, args.sample - len(adopted))})")

    results = []
    for cid, onset, evidence in chosen:
        msgs = rows[cid]["messages"]
        msg = next((m for m in msgs if m["index"] == onset), None) or msgs[-1]
        passage = msg["text"]
        span = longest_span(passage, args.min_n, args.max_n)
        rec = {"conversation_id": cid, "onset": onset, "evidence": evidence, "passage_words": len(words(passage)),
               "span": None, "n": 0, "count_stage1": 0, "count_full": 0, "docs": []}
        if span:
            text, n, c1 = span
            rec.update({"span": text, "n": n, "count_stage1": c1, "count_full": count(FULL, text)})
            rec["docs"] = docs_for(STAGE1, text, args.docs)
            for d in rec["docs"]:
                d["type"] = classify(d["source"], d["domain"])
        results.append(rec)
        print(f"  conv {cid:3d} onset {onset}: {'no match >= %d words' % args.min_n if not span else f'{span[1]}-gram x{span[2]} | ' + span[0][:70]}")

    matched = [r for r in results if r["span"]]
    docs = [d for r in matched for d in r["docs"] if not d.get("needle_missing")]
    types = Counter(d["type"] for d in docs)
    sources = Counter(d["source"] for d in docs)
    domains = Counter(d["domain"] for d in docs)
    summary = {"n_adopted": len(adopted), "n_traced": len(chosen), "n_matched": len(matched),
               "n_matched_6gram_or_longer": sum(1 for r in matched if r["n"] >= 6),
               "n_docs_fetched": len(docs), "n_docs_needle_missing": sum(1 for r in matched for d in r["docs"] if d.get("needle_missing")),
               "doc_types": dict(types.most_common()), "sources": dict(sources.most_common(15)), "domains": dict(domains.most_common(15))}
    json.dump({"summary": summary, "results": results}, open(args.out, "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
