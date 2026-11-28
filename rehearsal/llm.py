"""LLM client: OpenRouter (OpenAI-compatible) via stdlib.

- Loads ../.env automatically (OPENROUTER_API_KEY).
- Disk cache keyed on (model, system, user, temperature, seed): reruns are free and
  demos replay instantly. Pass a different seed to get a fresh sample.
- Parallel calls via chat_many().
- Tracks spend (OpenRouter returns cost in usage).

Env:
  OPENROUTER_API_KEY   required
  ACTOR_MODEL          bulk actor model   (default anthropic/claude-haiku-5.5)
  REPORT_MODEL         report/judge model (default anthropic/claude-sonnet-5.5)
  OPENROUTER_BASE_URL  any OpenAI-compatible server, e.g. a vLLM endpoint on CSC
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_env() -> None:
    for path in (os.path.join(HERE, ".env"), os.path.join(HERE, "..", ".env")):
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    os.environ.setdefault(k, v)


_load_env()
ACTOR_MODEL = os.environ.get("ACTOR_MODEL", "anthropic/claude-haiku-5.5")
REPORT_MODEL = os.environ.get("REPORT_MODEL", "anthropic/claude-sonnet-5.5")
BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
CACHE_DIR = os.path.join(HERE, "cache")
SPEND = {"usd": 0.0, "calls": 0, "cached": 0}
# Hard cap per process: once reached, calls raise LLMError and the engine falls back to offline actors.
BUDGET_USD = float(os.environ.get("LLM_BUDGET_USD", "3"))
_lock = threading.Lock()


class LLMError(RuntimeError):
    pass


def _extract_json(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    candidate = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        raise LLMError(f"reply was not JSON: {e}: {text[:300]}") from e


def _post(payload: dict) -> dict:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        if "openrouter.ai" in BASE_URL:
            raise LLMError("OPENROUTER_API_KEY not set (use --offline to run without it)")
        key = "EMPTY"  # self-hosted OpenAI-compatible servers (e.g. vLLM on CSC Roihu) need no key
    req = urllib.request.Request(BASE_URL.rstrip("/") + "/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          "X-Title": "strategy-rehearsal"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())


def chat(system: str, user: str, model: str | None = None, temperature: float = 0.7, seed: int = 0,
         max_tokens: int = 2000, as_json: bool = True, retries: int = 3, extra: dict | None = None):
    """extra: provider-specific payload fields (e.g. {"reasoning": {"max_tokens": 4000}} on OpenRouter);
    servers that don't know a field ignore it."""
    model = model or ACTOR_MODEL
    key = hashlib.sha256(json.dumps([model, system, user, temperature, seed, as_json]
                                    + ([extra] if extra else [])).encode()).hexdigest()[:24]
    path = os.path.join(CACHE_DIR, key + ".json")
    if os.path.exists(path):
        with _lock:
            SPEND["cached"] += 1
        content = json.load(open(path, encoding="utf-8"))["content"]
        return _extract_json(content) if as_json else content
    with _lock:
        if SPEND["usd"] >= BUDGET_USD:
            raise LLMError(f"budget reached (${SPEND['usd']:.2f} of ${BUDGET_USD:.2f}); set LLM_BUDGET_USD to raise it")
    payload = {"model": model, "temperature": temperature, "seed": seed, "max_tokens": max_tokens,
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "usage": {"include": True}}
    if as_json:
        payload["response_format"] = {"type": "json_object"}
    if extra:
        payload.update(extra)
    last = None
    for attempt in range(retries + 1):
        try:
            data = _post(payload)
            with _lock:  # count the cost of every reply, including ones we can't use
                SPEND["usd"] += float((data.get("usage") or {}).get("cost") or 0)
                SPEND["calls"] += 1
            choice = data["choices"][0]
            content = choice["message"]["content"]
            if not content:
                last = f"empty reply (finish_reason={choice.get('finish_reason')})"
                if choice.get("finish_reason") == "length":
                    # Hidden reasoning used the whole output budget. Retry ONCE with reasoning off and a bigger
                    # budget (an identical retry would hit the same limit and pay again). Counted in SPEND.
                    if (payload.get("reasoning") or {}).get("enabled") is False:
                        break
                    payload["reasoning"] = {"enabled": False}
                    payload["max_tokens"] = max(2 * payload["max_tokens"], 4000)
                    with _lock:
                        SPEND["reasoning_off_retries"] = SPEND.get("reasoning_off_retries", 0) + 1
                    continue
                time.sleep(1.5 * (attempt + 1))
                continue
            out = _extract_json(content) if as_json else content
            os.makedirs(CACHE_DIR, exist_ok=True)
            json.dump({"model": model, "content": content}, open(path, "w", encoding="utf-8"))
            return out
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300]!r}"
            if e.code in (400, 401, 402, 403):
                break
        except (urllib.error.URLError, KeyError, IndexError, LLMError, TimeoutError, json.JSONDecodeError) as e:
            last = e
        time.sleep(1.5 * (attempt + 1))
    raise LLMError(f"LLM call failed ({model}): {last}")


def chat_json(system: str, user: str, **kw) -> dict:
    return chat(system, user, as_json=True, **kw)


def chat_many(jobs: list[tuple[str, str]], workers: int = 8, **kw) -> list:
    """Run (system, user) pairs in parallel; failures come back as LLMError instances."""
    def one(j):
        try:
            return chat(j[0], j[1], **kw)
        except LLMError as e:
            return e
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(one, jobs))


def spend_line() -> str:
    extra = f", {SPEND['reasoning_off_retries']} retried with reasoning off" if SPEND.get("reasoning_off_retries") else ""
    return f"LLM: {SPEND['calls']} calls (${SPEND['usd']:.4f}), {SPEND['cached']} cached{extra}"
