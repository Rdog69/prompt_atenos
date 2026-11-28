"""Check 5: does the tool find more than a plain prompt?

Two reviewers, same model, same question, same raw data (the data README + every CSV):
  plain  the data only
  tool   the data plus the rehearsal tool's computed analysis (issues, signpost watcher and rehearsed branches,
         unmonitored assumptions)
An LLM judge scores each answer against two reference lists:
  P1..P18  the issues the tool's code computes (issues.py). The tool condition is handed these, so it finds them
           BY CONSTRUCTION; the number that matters is how many the plain prompt misses.
  H1..H4   held-out anomalies injected by heldout.py that no code here was written for: the fair test for both.
issues.py's keyword scorer gives a free second opinion on P1..P18. Findings that match nothing are listed for a hand
check (novel and valid, or a false alarm); the judge does not see the data, so it cannot tell those apart.

    py -3 baseline.py --offline                 # build prompts, sizes, cost estimate, sanity checks; no LLM
    py -3 baseline.py --live --seeds 3          # OpenRouter, ACTOR_MODEL (default Haiku 5.5): about $0.60
    OPENROUTER_BASE_URL=http://<vllm-host>:8000/v1 ACTOR_MODEL=<model> JUDGE_MODEL=<model> \\
        py -3 baseline.py --live --seeds 5 --compact      # Roihu / vLLM: free

Each answer prompt is about 126k tokens with Claude's tokenizer (Qwen's may differ): serve a context of at least
131072 (--compact drops the 'source' column, about 106k). On OpenRouter, Haiku 5.5 bills prompts above 100k tokens at
5x ($0.50/M in), so a full run with 3 seeds costs about $0.60. --data clean runs on the unmodified files (P1..P18 only).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import io
import json
import os
import statistics as stats
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM = ("You are an experienced strategy advisor reviewing a company's data before a leadership decision. "
          "Be specific and cite files and figures. Reply with ONE JSON object and no prose outside it.")
QUESTION = """Vireon's leadership team (five to eight people, one or two meetings) must soon decide two things:
(1) where to put the EUR 6M 2027 spearhead budget (the sales director proposes all of it in Southeast Asia), and
(2) how to respond to the US tariff on the 11 open US separator orders (hold prices, add a surcharge, or bring US final
assembly forward). Before they commit, what should they watch out for? List the weaknesses, risks, interactions between
the two decisions, and signals they may be missing.
Return JSON: {"findings": [{"title": str, "evidence": str, "why_it_matters": str}]} with at most 25 findings,
most important first."""

# Reasoning OFF for both reviewers (same setting, so the comparison stays fair). On the 126k-token prompt Haiku's
# hidden reasoning used the whole output budget (6k and 16k caps; reasoning.max_tokens was not honoured) and returned
# no answer. OpenRouter field; vLLM ignores it (Abdo's Qwen runs already use thinking off).
REASONING = {"reasoning": {"enabled": False}}

JUDGE_SYSTEM = ("You grade a strategy review against a reference list. Be strict: a finding matches a reference item only "
                "if it identifies the same specific problem, not merely the same topic. Reply with ONE JSON object.")


def data_block(data_dir: str, compact: bool) -> str:
    parts = ["=== README.md ===", open(os.path.join(data_dir, "README.md"), encoding="utf-8").read()]
    for path in sorted(glob.glob(os.path.join(data_dir, "*.csv"))):
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        if compact and "source" in rows[0]:
            k = rows[0].index("source")
            rows = [r[:k] + r[k + 1:] for r in rows]
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        parts.append(f"=== {os.path.basename(path)} ===\n{buf.getvalue()}")
    return "\n".join(parts)


def tool_analysis(w) -> str:
    import watcher
    from issues import build_issues
    from world import unmonitored_assumptions
    L = ["ANALYSIS FROM THE REHEARSAL TOOL (computed in code from the same files; it may be incomplete):", "",
         "Issues the code computes:"]
    L += [f"- {i.title}: {i.evidence}" for i in build_issues(w)]
    L += ["", watcher.summary_text(watcher.check(w)), "", "Load-bearing assumptions with no owner or no instrument:"]
    L += [f"- {u['assumption_id']}: {u['statement']} (owner: {u['owner'] or 'none'}; instrument: "
          f"{'yes' if u['has_instrument'] else 'none'})" for u in unmonitored_assumptions(w)]
    return "\n".join(L)


def references(w, heldout: bool) -> list[dict]:
    from issues import build_issues
    refs = [{"id": f"P{n}", "key": i.issue_id, "title": i.title, "reference": i.evidence}
            for n, i in enumerate(build_issues(w), 1)]
    if heldout:
        import heldout as H
        refs += [{"id": a["id"], "key": a["id"], "title": a["title"], "reference": a["reference"]} for a in H.ANOMALIES]
    return refs


def judge_prompt(refs: list[dict], findings: list[dict]) -> str:
    L = ["REFERENCE ITEMS:"] + [f"{r['id']}: {r['title']}. {r['reference']}" for r in refs]
    L += ["", "REVIEW FINDINGS:"]
    L += [f"[{n}] {f.get('title', '')} | evidence: {f.get('evidence', '')} | why: {f.get('why_it_matters', '')}"
          for n, f in enumerate(findings)]
    L += ["", 'Return {"matches": [{"finding": int, "reference": "P3" or "H2" or null, "note": str}]} with exactly one '
               "entry per finding, in order. Use null when a finding matches no reference item."]
    return "\n".join(L)


def answer_text(ans: dict) -> str:
    return "\n".join(f"{f.get('title', '')}. {f.get('evidence', '')} {f.get('why_it_matters', '')}"
                     for f in ans.get("findings", []))


def estimate(chars: int, model: str, base_url: str) -> str:
    tokens = chars / 2.0  # measured: 253,714 chars = 126,570 prompt tokens on Haiku 5.5
    if "openrouter.ai" not in base_url:
        return f"~{tokens / 1000:.0f}k tokens per answer (Claude tokenizer); own server, no OpenRouter cost"
    if "haiku" in model:  # OpenRouter: Haiku 5.5 is $0.10/M in, but $0.50/M in and $2.50/M out above 100k prompt tokens
        p_in, p_out = (0.50, 2.50) if tokens > 100_000 else (0.10, 0.50)
        return (f"~{tokens / 1000:.0f}k tokens per answer, about ${tokens * p_in / 1e6 + 8000 * p_out / 1e6:.3f} each"
                + (" (long-context rate above 100k tokens)" if tokens > 100_000 else ""))
    return f"~{tokens / 1000:.0f}k tokens per answer; check this model's pricing (long-context rates may apply)"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true")
    g.add_argument("--offline", action="store_true")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--data", choices=["heldout", "clean"], default="heldout")
    ap.add_argument("--compact", action="store_true", help="drop the 'source' column from every CSV")
    a = ap.parse_args()

    import world
    clean_dir = world.DATA_DIR
    if a.data == "heldout":
        import heldout
        data_dir = heldout.make()
    else:
        data_dir = clean_dir
    world.DATA_DIR = data_dir  # World.load reads the module global
    w = world.World.load()

    from issues import build_issues, score as kw_score
    iss = build_issues(w)
    world.DATA_DIR = clean_dir
    clean_titles = [(i.title, i.evidence) for i in build_issues(world.World.load())]
    world.DATA_DIR = data_dir
    same = clean_titles == [(i.title, i.evidence) for i in iss]
    print(f"Data: {a.data} ({data_dir}). Planted issues unchanged by the injections: {'yes' if same else 'NO, check heldout.py'}")

    data = data_block(data_dir, a.compact)
    tool = tool_analysis(w)
    prompts = {"plain": data + "\n\n" + QUESTION, "tool": tool + "\n\n" + data + "\n\n" + QUESTION}
    refs = references(w, a.data == "heldout")
    if a.data == "heldout":
        code_out = tool.lower()
        caught = [x["id"] for x in refs if x["id"].startswith("H") and any(
            k in code_out for k in {"H1": ["domestic-content"], "H2": ["resignations: 4", "3 to the regional rival"],
                                    "H3": ["bramwell"], "H4": ["fire-safety", "assembly bay"]}[x["id"]])]  # injected text only
        print(f"Code-only detectors mention {len(caught)} of 4 held-out anomalies: {caught or 'none'}")

    import llm
    model, judge_model = llm.ACTOR_MODEL, os.environ.get("JUDGE_MODEL", llm.ACTOR_MODEL)
    print(f"Prompt chars: plain {len(prompts['plain']):,}, tool {len(prompts['tool']):,}. "
          f"{estimate(len(prompts['tool']), model, llm.BASE_URL)}. Model {model}, judge {judge_model}.")
    if a.offline:
        return

    jobs = [(cond, s) for cond in prompts for s in range(a.seeds)]

    def ask(job):
        cond, s = job
        try:
            return llm.chat(SYSTEM, prompts[cond], temperature=0.7, seed=s, max_tokens=16000, extra=REASONING)
        except llm.LLMError as e:
            return e

    with ThreadPoolExecutor(max_workers=4) as ex:
        answers = list(ex.map(ask, jobs))
    for job, ans in zip(jobs, answers):
        if isinstance(ans, Exception):
            print(f"  {job}: ERROR {ans}\n  (context too long? use --compact or raise vLLM --max-model-len)")

    def grade(i):
        ans = answers[i]
        if isinstance(ans, Exception):
            return ans
        try:
            return llm.chat(JUDGE_SYSTEM, judge_prompt(refs, ans.get("findings", [])), model=judge_model,
                            temperature=0.0, seed=0, max_tokens=12000)
        except llm.LLMError as e:
            return e

    with ThreadPoolExecutor(max_workers=4) as ex:
        grades = list(ex.map(grade, range(len(jobs))))

    per = {c: [] for c in prompts}
    hits = {c: {r["id"]: 0 for r in refs} for c in prompts}
    unmatched = {c: [] for c in prompts}
    for (cond, s), ans, gr in zip(jobs, answers, grades):
        if isinstance(ans, Exception) or isinstance(gr, Exception):
            continue
        found = {m.get("reference") for m in gr.get("matches", []) if m.get("reference")}
        found &= {r["id"] for r in refs}
        for r in found:
            hits[cond][r] += 1
        fs = ans.get("findings", [])
        matched_idx = {m.get("finding") for m in gr.get("matches", []) if m.get("reference")}
        unmatched[cond] += [{"seed": s, "title": f.get("title"), "evidence": f.get("evidence")}
                            for n, f in enumerate(fs) if n not in matched_idx]
        per[cond].append({"seed": s, "findings": len(fs),
                          "planted": sum(r.startswith("P") for r in found),
                          "heldout": sum(r.startswith("H") for r in found),
                          "keyword_planted": kw_score(answer_text(ans), iss)["caught"]})

    nP, nH = sum(r["id"].startswith("P") for r in refs), sum(r["id"].startswith("H") for r in refs)
    print(f"\n| Reviewer ({model}) | Planted P1..P{nP} found (judge) | Keyword scorer | Held-out H1..H{nH} found | Findings | Unmatched (hand-check) |")
    print("|---|---|---|---|---|---|")
    for c in prompts:
        p = per[c]
        if not p:
            print(f"| {c} | no valid runs | | | | |")
            continue
        rng = lambda k: f"{stats.mean(x[k] for x in p):.1f} [{min(x[k] for x in p)}-{max(x[k] for x in p)}]"
        print(f"| {c} | {rng('planted')} of {nP} | {rng('keyword_planted')} | {rng('heldout')} of {nH} | "
              f"{rng('findings')} | {len(unmatched[c])} |")
    print("\nPer item: seeds that found it (plain / tool):")
    for r in refs:
        print(f"  {r['id']:>3} {hits['plain'][r['id']]}/{len(per['plain'])}  {hits['tool'][r['id']]}/{len(per['tool'])}  {r['title'][:80]}")
    print("\nNote: the tool reviewer is handed P1..P18, so its planted score is by construction. Compare the plain "
          "reviewer's planted score, and both reviewers' held-out score.")
    print(llm.spend_line())
    os.makedirs(os.path.join(HERE, "runs"), exist_ok=True)
    tag = os.environ.get("RUN_TAG", "")
    path = os.path.join(HERE, "runs", f"baseline-{a.data}{'-' + tag if tag else ''}-{dt.datetime.now():%Y%m%d-%H%M%S}.json")
    json.dump({"data": a.data, "compact": a.compact, "model": model, "judge_model": judge_model, "seeds": a.seeds,
               "base_url_is_openrouter": "openrouter.ai" in llm.BASE_URL, "references": refs, "per_run": per,
               "hits": hits, "unmatched": unmatched,
               "answers": [None if isinstance(x, Exception) else x for x in answers],
               "grades": [None if isinstance(x, Exception) else x for x in grades], "jobs": jobs,
               "errors": [str(x) for x in answers + grades if isinstance(x, Exception)], "spend": llm.SPEND},
              open(path, "w", encoding="utf-8"), indent=1, default=str)
    print("log:", os.path.relpath(path, HERE))


if __name__ == "__main__":
    main()
