"""Thin wrapper over the Fireworks serverless Training API. Free tier only: it refuses to open a paid run."""
import json, os, pathlib, sys, urllib.request

KEY_FILE = pathlib.Path.home() / "secrets" / "fireworks_platform.key"
os.environ["FIREWORKS_API_KEY"] = KEY_FILE.read_text().strip()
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
