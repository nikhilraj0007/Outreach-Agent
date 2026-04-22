"""
OpenAI LLM wrapper. Provider-swappable.
Uses gpt-5.4-mini for complex tasks and gpt-5.4-nano for bulk operations.
"""

import os
import json
import logging
from typing import Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

_client: Optional[OpenAI] = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise ValueError("OPENAI_API_KEY must be set")
        _client = OpenAI(api_key=api_key)
    return _client


def get_primary_model() -> str:
    """Primary model for personalization + complex tasks."""
    return os.getenv("LLM_MODEL_PRIMARY", "gpt-4o-mini")


def get_secondary_model() -> str:
    """Secondary model for classification + bulk tasks (cheaper)."""
    return os.getenv("LLM_MODEL_SECONDARY", "gpt-4o-mini")


def llm_call(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 1000,
    json_mode: bool = False,
) -> str:
    """
    Make a completion call to the LLM.
    Returns the raw text content of the response.
    """
    client = _get_client()
    model = model or get_primary_model()

    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        response = client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content or ""
        logger.info(f"LLM call ({model}): {len(content)} chars, "
                     f"{response.usage.total_tokens if response.usage else '?'} tokens")
        return content
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise


def llm_json_call(
    system_prompt: str,
    user_prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.3,
) -> dict:
    """
    Make a completion call that returns parsed JSON.
    Lower temperature for more deterministic output.
    """
    raw = llm_call(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        model=model,
        temperature=temperature,
        json_mode=True,
    )

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        return json.loads(raw)


def classify_industry(website_content: str) -> list[str]:
    """Classify company industry from website content. Uses secondary (cheap) model."""
    from packages.shared.constants import INDUSTRY_TAGS, INDUSTRY_CLASSIFICATION_PROMPT

    result = llm_json_call(
        system_prompt=INDUSTRY_CLASSIFICATION_PROMPT["system"],
        user_prompt=INDUSTRY_CLASSIFICATION_PROMPT["user"].format(
            website_content=website_content[:2000],
            tags_list=json.dumps(INDUSTRY_TAGS),
        ),
        model=get_secondary_model(),
    )

    if isinstance(result, list):
        return [tag for tag in result if tag in INDUSTRY_TAGS]
    return []


def personalize_email(step: int, lead_data: dict) -> dict:
    """Generate personalized email using LLM. Returns {subject, body}."""
    from packages.shared.constants import PERSONALIZATION_PROMPTS

    step_key = f"step_{step}"
    prompts = PERSONALIZATION_PROMPTS.get(step_key)
    if not prompts:
        raise ValueError(f"No prompts for step {step}")

    model = get_primary_model() if step == 1 else get_secondary_model()

    return llm_json_call(
        system_prompt=prompts["system"],
        user_prompt=prompts["user"].format(**lead_data),
        model=model,
    )


def classify_reply(reply_text: str) -> dict:
    """
    Classify an inbound reply. Returns {classification, confidence, proposed_action, proposed_reply}.
    Uses secondary model for cost efficiency.
    """
    from packages.shared.constants import REPLY_CLASSIFICATION_PROMPT

    return llm_json_call(
        system_prompt=REPLY_CLASSIFICATION_PROMPT["system"],
        user_prompt=REPLY_CLASSIFICATION_PROMPT["user"].format(reply_text=reply_text),
        model=get_secondary_model(),
        temperature=0.2,
    )
