import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.logic import parse_model_answer, verdict
from app.main import run
from app.model_adapter import MockAdapter

TODAY = date(2026, 12, 25)


def ans(**kw):
    base = {"product": "Susu UHT", "expiry_date": "2027-03-15",
            "allergens": ["milk"], "confidence": "high", "unreadable_parts": []}
    base.update(kw)
    return json.dumps(base)


def test_parse_clean():
    p = parse_model_answer(ans())
    assert p["ok"] and p["expiry_date"] == "2027-03-15" and p["allergens"] == ["milk"]


def test_parse_with_prose_around_json():
    p = parse_model_answer("Here is the label: " + ans() + " hope that helps")
    assert p["ok"]


def test_parse_rejects_bad_date_format():
    assert not parse_model_answer(ans(expiry_date="15/03/2027"))["ok"]


def test_parse_rejects_impossible_date():
    assert not parse_model_answer(ans(expiry_date="2027-02-30"))["ok"]


def test_parse_no_json():
    assert not parse_model_answer("I cannot read this")["ok"]


def test_verdict_ok():
    v = verdict(parse_model_answer(ans()), today=TODAY)
    assert v["status"] == "OK" and v["days_left"] == 80


def test_verdict_expired():
    v = verdict(parse_model_answer(ans(expiry_date="2026-11-01")), today=TODAY)
    assert v["status"] == "EXPIRED" and v["days"] == 54


def test_verdict_expiring_soon():
    v = verdict(parse_model_answer(ans(expiry_date="2027-01-10")), today=TODAY)
    assert v["status"] == "EXPIRING_SOON" and v["days_left"] == 16


def test_verdict_uncertain_when_date_unreadable():
    p = parse_model_answer(ans(expiry_date=None, confidence="low",
                               unreadable_parts=["expiry_date"]))
    assert verdict(p, today=TODAY)["status"] == "UNCERTAIN"


def test_verdict_uncertain_on_garbage():
    assert verdict(parse_model_answer("???"), today=TODAY)["status"] == "UNCERTAIN"


def test_mock_run_is_labelled():
    out = run("examples/label_ok.png", MockAdapter(ans()))
    assert out["source"] == "mock" and out["verdict"]["status"] in ("OK", "EXPIRING_SOON", "EXPIRED")


def test_parse_accepts_string_null_date():
    p = parse_model_answer(ans(expiry_date="null", confidence="medium"))
    assert p["ok"] and p["expiry_date"] is None
    assert verdict(p, today=TODAY)["status"] == "UNCERTAIN"
