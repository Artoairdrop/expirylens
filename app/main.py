"""ExpiryLens CLI: photo -> VisionPsy2 -> validated expiry verdict.

Usage:
  python3 -m app.main examples/label_ok.png          # real local model
  python3 -m app.main examples/label_ok.png --mock   # wiring demo, labelled
"""
import argparse
import json
import sys

from app.logic import PROMPT, parse_model_answer, verdict
from app.model_adapter import MockAdapter, VisionPsyAdapter

MOCK_ANSWER = json.dumps({
    "product": "Susu UHT Coklat 250ml", "expiry_date": "2027-03-15",
    "allergens": ["milk"], "confidence": "high", "unreadable_parts": []})


def run(image_path, adapter):
    answer = adapter.ask(image_path, PROMPT)
    parsed = parse_model_answer(answer["text"])
    return {"image": image_path, "source": answer["source"],
            "model_answer": answer["text"], "parsed": parsed,
            "verdict": verdict(parsed)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--mock", action="store_true",
                    help="use labelled mock instead of the real model")
    args = ap.parse_args()
    adapter = MockAdapter(MOCK_ANSWER) if args.mock else VisionPsyAdapter()
    print(json.dumps(run(args.image, adapter), indent=2, ensure_ascii=False))
    sys.exit(0)
