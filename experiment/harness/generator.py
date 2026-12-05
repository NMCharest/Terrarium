"""Thin local generator over llama.cpp (llama-server binary, localhost HTTP).

ENV-G only. One frozen checkpoint, one runtime build, explicit per-call seed.
No retries, no repair, no evaluation feedback. Returns raw text plus
provenance metadata and the exact model-facing input string.

The server is a private child process on 127.0.0.1; it is started at
construction, health-checked, and terminated on close. Client uses only the
Python standard library.
"""

import atexit
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class LocalGenerator:
    def __init__(self, config: dict):
        gen = config["generator"]
        self.config = gen
        model_path = ROOT / gen["model_path"]
        server_exe = ROOT / gen["runtime_binary"]
        if not model_path.is_file():
            raise FileNotFoundError(model_path)
        if not server_exe.is_file():
            raise FileNotFoundError(server_exe)
        self.template = (ROOT / "config" / "chat_template.txt").read_text(encoding="utf-8")
        self.system_prompt = gen["system_prompt"]
        self.port = gen.get("server_port", 8731)
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.runtime_version = gen["runtime_version"]
        self.process = subprocess.Popen(
            [
                str(server_exe),
                "-m", str(model_path),
                "-c", str(gen["n_ctx"]),
                "-ngl", str(gen["n_gpu_layers"]),
                "--host", "127.0.0.1",
                "--port", str(self.port),
                "--no-webui",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=str(server_exe.parent),
        )
        atexit.register(self.close)
        self._wait_healthy(timeout_seconds=300)

    def _wait_healthy(self, timeout_seconds: float):
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise RuntimeError(
                    f"llama-server exited early with code {self.process.returncode}"
                )
            try:
                with urllib.request.urlopen(self.base_url + "/health", timeout=5) as resp:
                    if resp.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                pass
            time.sleep(1.0)
        raise TimeoutError("llama-server did not become healthy in time")

    def close(self):
        if getattr(self, "process", None) and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.kill()

    def render(self, user_prompt: str) -> str:
        return self.template.replace("{system}", self.system_prompt).replace(
            "{user}", user_prompt
        )

    def generate(self, prompt: str, seed: int) -> dict:
        model_input = self.render(prompt)
        payload = {
            "prompt": model_input,
            "seed": seed,
            "stop": self.config["stop"],
            "cache_prompt": False,
            "temperature": self.config["temperature"],
            "top_p": self.config["top_p"],
            "n_predict": self.config["max_new_tokens"],
        }
        request = urllib.request.Request(
            self.base_url + "/completion",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        start = time.perf_counter()
        with urllib.request.urlopen(request, timeout=600) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        duration = time.perf_counter() - start
        timings = body.get("timings", {})
        if body.get("stopped_limit"):
            finish_reason = "length"
        elif body.get("stopped_eos") or body.get("stopped_word") or body.get("stop_type"):
            finish_reason = "stop"
        else:
            finish_reason = None
        return {
            "text": body.get("content", ""),
            "finish_reason": finish_reason,
            "model_input": model_input,
            "model_id": self.config["model_id"],
            "model_revision": self.config["model_revision"],
            "runtime": self.runtime_version,
            "quantization": self.config["quantization"],
            "seed": seed,
            "sampling": {
                "temperature": self.config["temperature"],
                "top_p": self.config["top_p"],
                "max_tokens": self.config["max_new_tokens"],
            },
            "input_tokens": body.get("tokens_evaluated") or timings.get("prompt_n"),
            "output_tokens": body.get("tokens_predicted") or timings.get("predicted_n"),
            "duration_seconds": round(duration, 3),
        }


def load_config() -> dict:
    with open(ROOT / "config" / "experiment.json", "r", encoding="utf-8") as handle:
        return json.load(handle)
