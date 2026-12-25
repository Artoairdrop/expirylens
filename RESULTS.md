# RESULTS — ExpiryLens (Track 01 Everyday apps)

Pre-window prototype runs, **25 Dec 2026 ~23:05 WIB**, real local
inference (not mock). Fresh runs will be re-executed and timestamped
during the 11–17 Jan 2027 submission window.

Device: Muse VM, 4 CPU (1.5 shared), ~7.8 GB RAM, no GPU.
Model: qvac/VisionPsy2-850M-GGUF Q4_K_M-imat (463,741,120 B) + mmproj
Q8 (113,564,288 B) = 578 MB, Apache-2.0, via llama-cpp-python 0.3.38
(Qwen25VLChatHandler; the Llava15 handler template made the model
refuse — handler choice matters). ~14–17 s per label on this VM.
Prompt: `app/logic.py:PROMPT` (JSON-only, never guess a date).

## Three examples (one blurry/confusing, per track rules)

| # | Image | Expected | VisionPsy2 raw answer | Final verdict | Correction? |
|---|-------|----------|-----------------------|---------------|-------------|
| 1 | examples/label_ok.png | Susu UHT Coklat, EXP 2027-03-15, milk → OK | `{"product": "Susu UHT Coklat", "expiry_date": "2027-03-15", "allergens": [], "confidence": "high", "unreadable_parts": []}` | OK, 80 days left | Allergen "milk" missed by model — marked, not hidden |
| 2 | examples/label_expired.png | Yogurt Stroberi, EXP 2026-11-01, milk+soy → EXPIRED | `{"product": "Yogurt Stroberi", "expiry_date": "2026-11-01", "allergens": ["milk", "soy"], "confidence": "high", "unreadable_parts": []}` | EXPIRED, 54 days ago | None — exact read |
| 3 | examples/label_blurry.png (blur 6px + 8° rotation, tricky case) | Biskuit Gandum, EXP 2027-01-10, wheat+egg | `{"product": "Biskuit Gandum", "expiry_date": "null", "allergens": [], "confidence": "medium", "unreadable_parts": ["containing wheat, egg"]}` | UNCERTAIN — human must confirm | Model refused to guess the blurry date: correct safe behaviour |

Score on synthetic labels: expiry date 2/3 exact + 1 honest refusal,
0 guessed dates, allergens 1/3 complete.

## Tricky case note

Expected EXP 2027-01-10; VisionPsy2 returned `"null"` (the word, not
JSON null) with medium confidence instead of inventing a date — exactly
what the prompt asks. Two improvements we'd like from Research:
(1) emit real JSON null, not the string; (2) allergen lines
("Contains: milk") were dropped in 2 of 3 reads even when the date was
read perfectly. Our parser now accepts the string "null" and routes it
to UNCERTAIN.

## Logic tests

12/12 unit tests pass (parsing, date validation, verdicts, UNCERTAIN
routing, string-null handling, mock labelling) — 25 Dec 2026.
