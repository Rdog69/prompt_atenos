# Prompt for Abdo's Claude: Roihu run of the backtest and baseline

Paste everything below the line into Claude Code on the machine that reaches Roihu.

---

I need you to run two evaluation scripts from my teammate Frank's branch on our Roihu vLLM setup, and send back the raw result files. **Run the scripts exactly as written.** If something fails, stop and report the exact command and error; don't patch the scripts, or the results stop being comparable with Frank's OpenRouter runs.

**Git rules:**
- Never commit or push to `frank/rehearsal-engine` or `master`.
- Use a separate detached worktree for Frank's code.
- Push results only to a new branch of mine, `abderahim-roihu-results`.

**1. Get the code (read-only)**
```bash
cd <your clone of github.com/Rdog69/prompt_atenos>
git fetch origin
git worktree add ../atenos-frank-eval origin/frank/rehearsal-engine --detach
cd ../atenos-frank-eval
python3 rehearsal/test_world.py        # must end with "ALL PASSED"; stdlib only, no pip installs
```

**2. Serve the model**
- Use the same Qwen model as for the 86-world run.
- `baseline.py` sends prompts of about 87k tokens (75k with `--compact`). Serve with `--max-model-len 98304` or more.
  - If the model's native context is 32k, enable YaRN rope scaling as the model card describes (e.g. factor 4).
  - If neither works, report the maximum context you can get and stop before step 4.
- `backtest.py` needs only about 2k tokens per call.
- Our `llm.py` sends `response_format: json_object`, `seed` and a `usage` field. vLLM ignores fields it doesn't know.

```bash
export OPENROUTER_BASE_URL=http://<vllm-host>:<port>/v1   # no API key needed for a non-OpenRouter URL
export ACTOR_MODEL=<served model name>
export JUDGE_MODEL=<served model name, or a bigger one if you have it>
export RUN_TAG=qwen
cd rehearsal
```

**3. Backtest (the 2025 pump surcharge, actors frozen at 31 May 2025)**
```bash
python3 backtest.py --offline           # must print "Leakage check: ... OK"
python3 backtest.py --live --seeds 20
```

**4. Baseline + held-out anomalies (check 5)**
```bash
python3 baseline.py --offline --compact # must print "Planted issues unchanged by the injections: yes"
python3 baseline.py --live --seeds 5 --compact
```

**5. Package the results** on my branch `abderahim-roihu-results`, in a folder `results/roihu-<YYYYMMDD>/`:
- `rehearsal/runs/backtest-*.json` and `rehearsal/runs/baseline-heldout-*.json`: the raw logs, unedited.
- The full console output of each live run, saved as `.txt`.
- **The raw per-world results behind the 86-world numbers**, plus the script that computed them:
  - "sales director cuts effort: 81% [67–90%] misaligned, 0% [0–8%] realigned";
  - the split-half test;
  - "the regulator imposes local content in 98% of worlds".

  Give the counts and denominators for each, the effort values per world, and the CI method (Wilson or other).
- A `README.md` with:
  - model name and revision, vLLM version, the context length actually served;
  - temperature and seeds;
  - wall time per script;
  - any errors or retries;
  - anything you had to change.

Then reply with the branch name, the commit hash, and the two markdown tables the scripts print.
