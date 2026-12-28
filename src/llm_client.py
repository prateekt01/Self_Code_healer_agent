"""OpenRouter client (OpenAI-compatible API)."""
import logging
import os

import openai
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI

load_dotenv()

logger = logging.getLogger(__name__)

BASE_URL = "https://openrouter.ai/api/v1"
# "openrouter/free" routes each request to an available free model.
DEFAULT_MODEL = "openrouter/free"

# Free model IDs change often: check https://openrouter.ai/models before relying on one.
FALLBACK_MODELS = ["openrouter/free", "z-ai/glm-5.3:free"]


def get_llm_with_model(model_name: str) -> ChatOpenAI:
    """Return a ChatOpenAI client for a specific OpenRouter model."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key.")
    return ChatOpenAI(base_url=BASE_URL, api_key=api_key, model=model_name, temperature=0)


def get_llm() -> ChatOpenAI:
    """Return a client for the model named in OPENROUTER_MODEL."""
    return get_llm_with_model(os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL))


def invoke_with_fallback(messages: str | list[BaseMessage] | list[dict[str, str]]) -> str:
    """Invoke each model in FALLBACK_MODELS until one succeeds.

    Args:
        messages: A prompt string or a list of chat messages.

    Returns:
        The stripped text of the first successful response.

    Raises:
        RuntimeError: If all fallback models fail.
    """
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]

    last_error: Exception | None = None

    for model in FALLBACK_MODELS:
        try:
            response = get_llm_with_model(model).invoke(messages)
            return response.content.strip()
        except openai.RateLimitError as e:
            last_error = e
            logger.warning("Rate limited (429) on %s, trying next model", model)
        except openai.APIError as e:
            last_error = e
            logger.warning("API error on %s: %s", model, e)
        except Exception as e:
            last_error = e
            logger.warning("Unexpected error on %s: %s", model, e)

    raise RuntimeError("All fallback models failed") from last_error