# Classifier Tool
# ===============
# STEP 1: Classify what type of issue this is.
#
# This tool uses the LLM to understand the type of issue.
"""
Classification tool — Step 1 of the agent workflow.

Uses the LLM to understand the customer's message and select one controlled
issue category. Returns OTHER as a fallback if classification fails.
"""
import json

from src.llm_client import client
from src.config import (
    OPENAI_MODEL,
    AGENT_TEMPERATURE,
    AGENT_MAX_TOKENS,
)
from src.models import ClassificationResult
from src.logger import logger


def build_classifier_prompt(ticket_text: str) -> str:
    return f"""
You are a customer support ticket classifier.

Customer message:
{ticket_text}

Return only valid JSON using exactly this structure:

{{
    "ticket_type": "ISSUE_TYPE",
    "confidence": 0.90,
    "reasoning": "Brief explanation of the classification"
}}

Do not include markdown, code fences, or any text outside the JSON object.
"""


def classify_ticket(ticket_text: str) -> ClassificationResult:
    prompt = build_classifier_prompt(ticket_text)

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Classifier returned an empty response.")

        data = json.loads(content)

        return ClassificationResult(
            ticket_type=data["ticket_type"],
            confidence=float(data["confidence"]),
            reasoning=data["reasoning"],
        )

    except Exception as e:
        logger.error(f"Classification failed: {e}")

        return ClassificationResult(
            ticket_type="GENERAL",
            confidence=0.0,
            reasoning=f"Classification failed: {e}",
        )