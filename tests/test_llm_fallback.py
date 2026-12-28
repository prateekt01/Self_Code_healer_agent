"""Tests for invoke_with_fallback, with no real API calls."""

from unittest.mock import MagicMock, patch

import httpx
import openai
import pytest

from src.llm_client import FALLBACK_MODELS, invoke_with_fallback


def _rate_limit_error() -> openai.RateLimitError:
    request = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions")
    response = httpx.Response(429, request=request)
    return openai.RateLimitError("rate limited", response=response, body=None)


def _llm(content: str | None = None, error: Exception | None = None) -> MagicMock:
    llm = MagicMock()
    if error:
        llm.invoke.side_effect = error
    else:
        llm.invoke.return_value.content = content
    return llm


@patch("src.llm_client.get_llm_with_model")
def test_first_model_succeeds(mock_get: MagicMock) -> None:
    mock_get.return_value = _llm("  ok  ")

    assert invoke_with_fallback("hi") == "ok"
    mock_get.assert_called_once_with(FALLBACK_MODELS[0])


@patch("src.llm_client.get_llm_with_model")
def test_falls_back_after_rate_limit(mock_get: MagicMock) -> None:
    mock_get.side_effect = [_llm(error=_rate_limit_error()), _llm("second")]

    assert invoke_with_fallback("hi") == "second"
    assert mock_get.call_count == 2


@patch("src.llm_client.get_llm_with_model")
def test_all_models_fail(mock_get: MagicMock) -> None:
    error = ValueError("boom")
    mock_get.return_value = _llm(error=error)

    with pytest.raises(RuntimeError, match="All fallback models failed") as exc:
        invoke_with_fallback("hi")

    assert exc.value.__cause__ is error
    assert mock_get.call_count == len(FALLBACK_MODELS)