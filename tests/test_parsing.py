import pytest
from lib.parsing import extract_json, repair_truncated, validate_ratings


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


TRUNCATED = ('```json\n{"additions": [{"name": "Governance", "definition": "who decides"}], '
             '"merges": [{"ids": ["D2", "D3"]}], "missing": [{"construct": "A", "why": "B"}, {"construct": "cut o')


def test_fragment_of_truncated_reply_is_rejected_when_keys_are_required():
    # Without `required` the first balanced inner object is returned (the bug behind the
    # archived `parsed` field of raw/minimax-m3__r1.json); with it, nothing is.
    assert extract_json(TRUNCATED) == {"name": "Governance", "definition": "who decides"}
    assert extract_json(TRUNCATED, required=("additions",)) is None


def test_required_keys_accept_a_complete_reply():
    assert extract_json('{"dimensions": []}', required=("dimensions",)) == {"dimensions": []}


def test_repair_truncated_keeps_only_complete_elements():
    assert repair_truncated(TRUNCATED) == {
        "additions": [{"name": "Governance", "definition": "who decides"}],
        "merges": [{"ids": ["D2", "D3"]}],
        "missing": [{"construct": "A", "why": "B"}],
    }


def test_repair_truncated_returns_none_without_json():
    assert repair_truncated("no json here") is None
