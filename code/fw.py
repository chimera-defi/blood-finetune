"""Thin wrapper over the Fireworks serverless Training API. Free tier only: it refuses to open a paid run."""
import json, os, pathlib, sys, urllib.request

KEY_FILE = pathlib.Path.home() / "secrets" / "fireworks_platform.key"
os.environ["FIREWORKS_API_KEY"] = os.environ.get("FIREWORKS_TRAINING_KEY") or KEY_FILE.read_text().strip()
os.environ["FIREWORKS_TRAINING_TIER"] = "free"

MODELS = {
    "glm": ("accounts/fireworks/models/glm-5p3-flash", "zai-org/GLM-5.3-Flash", "glm53_flash"),
    "inkling": ("accounts/fireworks/models/inkling-2-small", "thinkingmachines/Inkling-2-Small", "inkling2"),
}


class Run:
    """One free training session. Use as a context manager so the slot is always released."""

    def __init__(self, model, rank=32):
        from fireworks.training.sdk import FiretitanServiceClient
        from training.renderer import get_renderer
        from training.renderer.tokenizer import get_tokenizer

        self.base, tok, rend = MODELS[model]
        self.tokenizer = get_tokenizer(tok)
        self.renderer = get_renderer(rend, self.tokenizer)
        self.service = FiretitanServiceClient(
            api_key=os.environ["FIREWORKS_API_KEY"],
            base_url="https://api.fireworks.ai/training/v1/serverless",
        )
        self.rank = rank

    def __enter__(self):
        try:
            self.client = self.service.create_lora_training_client(
                base_model=self.base, rank=self.rank, training_tier="free"
            )
        except BaseException:
            self.close()
            raise
        print("session", self.service.training_session_id, "run", self.client.run_id, flush=True)
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        from training.utils.serverless import close_serverless_session

        try:
            if getattr(self.service, "training_session_id", None):
                close_serverless_session(self.service)
                print("session released", flush=True)
        except Exception as e:
            print("SESSION NOT RELEASED:", type(e).__name__, str(e)[:300], file=sys.stderr, flush=True)
        finally:
            self.service.close()

    def sampler(self, name):
        path = self.client.save_weights_for_sampler(name).result().path
        return path, self.service.create_sampling_client(model_path=path, tokenizer=self.tokenizer)


class DirectRenderer:
    """Prompt cut from the SFT rendering, so generation starts where the trained answer started
    (GLM: after an empty <think></think>; the stock generation prompt leaves <think> open)."""

    def __init__(self, inner, tokenizer):
        self.inner, self.tok = inner, tokenizer

    def build_generation_prompt(self, messages, **_):
        from fireworks.training import sdk
        from training.renderer import TrainOnWhat

        ex = self.inner.build_supervised_example(messages + [{"role": "assistant", "content": "QZXQ"}],
                                                 train_on_what=TrainOnWhat.LAST_ASSISTANT_TURN)[0]
        ids, mark = [int(x) for x in ex.to_ints()], self.tok.encode("QZXQ", add_special_tokens=False)
        cut = max(i for i in range(len(ids)) if ids[i:i + len(mark)] == mark)
        return sdk.ModelInput.from_ints(ids[:cut])

    def get_stop_sequences(self):
        return self.inner.get_stop_sequences()

    def parse_response(self, tokens):
        stop = set(self.get_stop_sequences())
        text = self.tok.decode([t for t in tokens if t not in stop])
        return {"role": "assistant", "content": text, "n_tokens": len(tokens)}, True
