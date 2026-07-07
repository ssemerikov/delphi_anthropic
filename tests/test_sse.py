from delphi.lib.llm_clients import parse_sse_content


def test_parse_sse_accumulates_delta_content():
    raw = (
        'data: {"choices":[{"index":0,"delta":{"role":"assistant","content":"OK"}}]}\n\n'
        'data: {"choices":[{"index":0,"delta":{"content":" READY"}}]}\n\n'
        'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n'
        'data: [DONE]\n\n'
    )
    assert parse_sse_content(raw) == "OK READY"


def test_parse_sse_ignores_non_data_lines():
    raw = ': comment\n\ndata: {"choices":[{"delta":{"content":"hi"}}]}\n\ndata: [DONE]\n\n'
    assert parse_sse_content(raw) == "hi"


def test_parse_sse_handles_malformed_chunk():
    raw = (
        'data: {bad json}\n\n'
        'data: {"choices":[{"delta":{"content":"good"}}]}\n\n'
        'data: [DONE]\n\n'
    )
    assert parse_sse_content(raw) == "good"
