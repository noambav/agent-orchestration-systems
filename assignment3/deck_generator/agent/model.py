"""The connection to the language model."""

import os

from langchain.agents.middleware import ModelRetryMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter

DEFAULT_REQUESTS_PER_MINUTE = 12
# One reply may hold many slide files. Some packages allow only 4,096 tokens unless told otherwise.
LONGEST_REPLY_TOKENS = 32_000
QUOTA_WAIT_SECONDS = 40  # Providers count quota by the minute and ask for a shorter wait than this.


class MissingSetting(RuntimeError):
    """A required environment variable is not set."""


def connect_model() -> BaseChatModel:
    """Connect to the model named by LLM_MODEL, using the key in LLM_API_KEY.

    LLM_REQUESTS_PER_MINUTE keeps the Run below the provider's limit; free plans allow few requests.
    """
    per_minute = float(os.environ.get("LLM_REQUESTS_PER_MINUTE") or DEFAULT_REQUESTS_PER_MINUTE)
    return init_chat_model(
        _required("LLM_MODEL"), api_key=_required("LLM_API_KEY"), timeout=600, max_retries=5,
        max_tokens=LONGEST_REPLY_TOKENS,
        rate_limiter=InMemoryRateLimiter(requests_per_second=per_minute / 60),
    )


def wait_for_quota() -> ModelRetryMiddleware:
    """Wait and repeat a model call that was refused because a per-minute quota was used up."""
    return ModelRetryMiddleware(
        max_retries=4, retry_on=_is_quota_error, on_failure="error",
        initial_delay=QUOTA_WAIT_SECONDS, backoff_factor=1.0,
    )


def _is_quota_error(error):
    # Waiting a minute does not help when the quota for the whole day is used up.
    return "429" in str(error) and "PerDay" not in str(error)


def _required(name):
    value = os.environ.get(name)
    if not value:
        raise MissingSetting(f"{name} is not set; copy .env.example to .env and fill it in")
    return value
