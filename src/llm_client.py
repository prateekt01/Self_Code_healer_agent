"""OpenRouter client (OpenAI-compatible API)."""
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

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
