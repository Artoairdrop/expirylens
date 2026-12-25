"""VisionPsy2 adapter: real local GGUF inference, or a labelled mock.

Real path: llama-cpp-python with the VisionPsy2-850M Q4_K_M GGUF +
mmproj (Q8) files in ../model/. Mock path exists only so the app logic
and tests run on machines without the model; mock answers are always
labelled source="mock" and must never be presented as model results.
"""
import base64
import os

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "model")
GGUF = os.path.join(MODEL_DIR, "VisionPsy2-850M-q4_k_m-imat.gguf")
MMPROJ = os.path.join(MODEL_DIR, "mmproj-VisionPsy2-850M-q8.gguf")


def model_files_present():
    return os.path.isfile(GGUF) and os.path.isfile(MMPROJ)


class VisionPsyAdapter:
    """Lazy-loads the local model; raises with the exact blocker if absent."""

    def __init__(self, n_ctx=4096, n_threads=4):
        if not model_files_present():
            raise FileNotFoundError(
                "model files missing; download qvac/VisionPsy2-850M-GGUF "
                "VisionPsy2-850M-q4_k_m-imat.gguf + mmproj-VisionPsy2-850M-q8.gguf "
                "into model/ (578 MB total, Apache-2.0)")
        from llama_cpp import Llama
        from llama_cpp.llama_chat_format import Qwen25VLChatHandler
        handler = Qwen25VLChatHandler(clip_model_path=MMPROJ, verbose=False)
        self.llm = Llama(model_path=GGUF, chat_handler=handler,
                         n_ctx=n_ctx, n_threads=n_threads, verbose=False)

    def ask(self, image_path, prompt, max_tokens=256):
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        out = self.llm.create_chat_completion(messages=[{
            "role": "user",
            "content": [
                {"type": "image_url",
                 "image_url": {"url": f"data:image/png;base64,{b64}"}},
                {"type": "text", "text": prompt},
            ],
        }], max_tokens=max_tokens, temperature=0)
        return {"source": "visionpsy2-850m-gguf-q4_k_m",
                "text": out["choices"][0]["message"]["content"]}


class MockAdapter:
    """Deterministic stand-in for tests/demo wiring. NOT model output."""

    def __init__(self, canned):
        self.canned = canned

    def ask(self, image_path, prompt, max_tokens=256):
        return {"source": "mock", "text": self.canned}
