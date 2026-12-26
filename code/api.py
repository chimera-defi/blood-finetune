"""Chat calls to general models: at most 2 at once, starts 1 s apart, hard stop on 403 or repeated 429."""
import json, os, pathlib, re, threading, time, urllib.error, urllib.request

HOME = pathlib.Path.home()
KEY = os.environ.get("FIREWORKS_INFERENCE_KEY") or (HOME / "secrets" / "fireworks_api.key").read_text().strip()
MODELS = {
    "deepseek-flash": "accounts/fireworks/models/deepseek-v4p1-flash",
    "glm-5.3-flash": "accounts/fireworks/models/glm-5p3-flash",
    "inkling-2-small": "accounts/fireworks/models/inkling-2-small",
    "glm-5.3": "accounts/fireworks/models/glm-5p3",
}
DEADLINE = 1500  # seconds for one answer
_sem, _lock, _last = threading.Semaphore(2), threading.Lock(), [0.0]
spent = {"calls": 0, "usd_list": 0.0}


class Stop(Exception):
    pass


def chat(model, messages, max_tokens=8000, temperature=0.0, effort="low"):
    body = {"model": MODELS.get(model, model), "messages": messages, "max_tokens": max_tokens,
            "temperature": temperature, "stream": True, "stream_options": {"include_usage": True}, **({"reasoning_effort": effort} if effort else {})}
    with _sem:
        for attempt in range(4):
            with _lock:
                time.sleep(max(0, 1.0 - (time.time() - _last[0])))
                _last[0] = time.time()
            req = urllib.request.Request("https://api.fireworks.ai/inference/v1/chat/completions",
                                         json.dumps(body).encode(),
                                         {"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "python"})
            try:
                text, u, why, t0 = [], {}, None, time.time()  # streamed: a long answer sends nothing for minutes otherwise
                with urllib.request.urlopen(req, timeout=300) as resp:
                    for line in resp:
                        if time.time() - t0 > DEADLINE:
                            why = "deadline"
                            break
                        if not line.startswith(b"data: {"):
                            continue
                        d = json.loads(line[6:])
                        u = d.get("usage") or u
                        for c in d.get("choices") or []:
                            text.append((c.get("delta") or {}).get("content") or "")
                            why = c.get("finish_reason") or why
                if why is None:
                    raise ConnectionError("stream ended early")
                spent["calls"] += 1
                spent["usd_list"] += u.get("cost") or 0
                return "".join(text), {**u, "finish": why}
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:300]
                if e.code in (401, 402, 403) or (e.code == 429 and attempt >= 1) or e.code == 400:
                    raise Stop(f"{e.code} {msg}")
                time.sleep(20 if e.code == 429 else 4)
            except (TimeoutError, urllib.error.URLError, ConnectionError, json.JSONDecodeError):
                time.sleep(4)
        raise Stop("no answer after 4 tries")


def json_of(text):
    text = re.sub(r"^\s*```\w*\n|\n```\s*$", "", text.strip())
    a, b = text.find("["), text.rfind("]")
    return json.loads(text[a:b + 1], strict=False)
