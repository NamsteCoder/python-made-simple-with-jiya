"""One safe doorway to the AI service. The rest of the program calls ask_llm()."""

import logging
import os

import openai

MODEL = os.getenv("AI_MODEL", "gpt-6.2-astra")
TIMEOUT_SECONDS = 30
MAX_INPUT_CHARACTERS = 4000

logger = logging.getLogger(__name__)
_client = None


class LLMError(Exception):
    """Raised when the AI service cannot give a usable answer."""


def get_client():
    """Create the client once. It reads OPENAI_API_KEY from the environment."""
    global _client
    if _client is None:
        if not os.getenv("OPENAI_API_KEY"):
            raise LLMError("OPENAI_API_KEY is not set. See .env.example")
        _client = openai.OpenAI(timeout=TIMEOUT_SECONDS, max_retries=2)
    return _client


def ask_llm(prompt, instructions="You are a helpful assistant.", client=None):
    """Send a prompt to the model and return its reply as text."""
    prompt = prompt.strip()
    if not prompt:
        raise LLMError("The prompt is empty")
    if len(prompt) > MAX_INPUT_CHARACTERS:
        raise LLMError(f"The prompt is longer than {MAX_INPUT_CHARACTERS} characters")

    client = client or get_client()
    try:
        response = client.responses.create(
            model=MODEL,
            instructions=instructions,
            input=prompt,
            max_output_tokens=300,
        )
    except openai.AuthenticationError:
        raise LLMError("The API key was rejected") from None
    except openai.RateLimitError:
        raise LLMError("Rate limit or spending limit reached. Try again later") from None
    except openai.APIConnectionError:
        raise LLMError("Could not reach the AI service") from None
    except openai.APIStatusError as error:
        raise LLMError(f"The AI service returned status {error.status_code}") from None

    usage = response.usage
    logger.info(
        "model=%s input_tokens=%s output_tokens=%s",
        MODEL,
        usage.input_tokens,
        usage.output_tokens,
    )
    text = response.output_text.strip()
    if not text:
        raise LLMError("The model returned an empty answer")
    return text
