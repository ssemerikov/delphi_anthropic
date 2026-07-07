import pytest
from delphi.lib.parsing import extract_json, validate_ratings


def test_extract_fenced_json():
    txt = 'blah\n```json\n{"a": 1}\n```\ntrailing'
    assert extract_json(txt) == {"a": 1}


def test_extract_fenced_json_without_lang():
    txt = 'pre\n```\n{"a": [1, 2]}\n```\npost'
    assert extract_json(txt) == {"a": [1, 2]}


def test_extract_bare_json():
    assert extract_json('noise {"x": [1,2]} more')["x"] == [1, 2]


def test_extract_nested_braces():
    txt = 'x {"a": {"b": 2}, "c": 3} y'
    assert extract_json(txt) == {"a": {"b": 2}, "c": 3}


def test_extract_returns_none_when_absent():
    assert extract_json("no json here") is None


def test_validate_ratings_ok():
    obj = {"criteria": [{"id": "C1", "relevance": 4, "clarity": 3, "feasibility": 3}]}
    validate_ratings(obj, ["C1"])  # no raise


def test_validate_ratings_missing_id():
    obj = {"criteria": [{"id": "C1", "relevance": 4, "clarity": 3, "feasibility": 3}]}
    with pytest.raises(ValueError):
        validate_ratings(obj, ["C1", "C2"])


def test_validate_ratings_bad_range():
    obj = {"criteria": [{"id": "C1", "relevance": 5, "clarity": 3, "feasibility": 3}]}
    with pytest.raises(ValueError):
        validate_ratings(obj, ["C1"])
