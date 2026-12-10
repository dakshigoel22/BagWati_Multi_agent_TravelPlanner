"""Model instances. Lazy so importing the package never needs API keys."""
from functools import lru_cache

from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_groq import ChatGroq

from src import config


@lru_cache
def perception_llm() -> ChatGroq:
    return ChatGroq(model=config.PERCEPTION_MODEL, api_key=config.GROQ_API_KEY)


@lru_cache
def reasoning_llm() -> ChatGroq:
    limiter = InMemoryRateLimiter(requests_per_second=0.15, check_every_n_seconds=0.1, max_bucket_size=1)
    return ChatGroq(model=config.REASONING_MODEL, api_key=config.GROQ_API_KEY,
                    temperature=0, max_retries=3, rate_limiter=limiter)


@lru_cache
def judge_llm():
    from langchain_google_genai import ChatGoogleGenerativeAI

    limiter = InMemoryRateLimiter(requests_per_second=0.2, check_every_n_seconds=0.1, max_bucket_size=1)
    return ChatGoogleGenerativeAI(model=config.JUDGE_MODEL, api_key=config.GEMINI_API_KEY,
                                  temperature=0, max_retries=3, rate_limiter=limiter)
