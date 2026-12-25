# ExpiryLens — read the label before you eat it

**VisionPsy Hackathon (Tether QVAC) · Track 01 Everyday apps**

Point a phone at a packaged food label. ExpiryLens uses the local
**VisionPsy2-850M** vision model to read the product, expiry date and
allergens, then gives one clear verdict: `OK`, `EXPIRING_SOON`,
`EXPIRED`, or `UNCERTAIN — human must confirm`. It runs fully on-device:
no photo ever leaves the phone, which matters for a camera pointed at
your kitchen.

The safety rule is the product: **the model is never allowed to guess a
date.** Blurry, hidden or low-confidence reads are marked UNCERTAIN and
routed to a human instead of being silently trusted.

## How it works

1. Photo → VisionPsy2-850M (GGUF Q4_K_M + mmproj Q8, 578 MB, Apache-2.0)
   with a strict JSON-only prompt (`app/logic.py:PROMPT`).
2. The answer is validated: real calendar date, `YYYY-MM-DD`, allergens
   list, confidence, unreadable parts. Anything invalid → UNCERTAIN.
3. Deterministic verdict logic (unit-tested) decides the action.

## Run it

```bash
# 1. model files (578 MB) into model/
hf download qvac/VisionPsy2-850M-GGUF \
  VisionPsy2-850M-q4_k_m-imat.gguf mmproj-VisionPsy2-850M-q8.gguf \
  --local-dir model
# 2. runtime
python3 -m venv .venv && .venv/bin/pip install llama-cpp-python pillow
# 3. ask a label
.venv/bin/python -m app.main path/to/your-label.png
# wiring demo without the model (output is labelled source="mock"):
python3 -m app.main path/to/your-label.png --mock
# tests (stdlib only)
python3 -m pytest tests -q   # or run the test functions directly
```

## Honest scope

- Prototype built 25 Dec 2026, ahead of the 11–17 Jan 2027 submission
  window; fresh verification runs will be timestamped in RESULTS.md
  during hackathon week (pre-window transparency).
- Example labels are synthetic (generated locally, no personal data);
  the PNGs are not committed to this repo — point the CLI at any label
  photo of your own. Real-photo tests are still owed.
- Mock mode exists only for wiring/tests and is always labelled
  `source="mock"`; it is never presented as model output.
- Not medical advice. Allergen/expiry decisions stay with the human,
  especially on UNCERTAIN.
