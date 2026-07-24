"""
Information-extraction tool — Step 2 of the agent workflow.

Uses the ticket text and classification result to identify priority,
customer sentiment, and the main issues described in the ticket.
"""
import json

from src.llm_client import client
from src.config import (
    OPENAI_MODEL,
    AGENT_TEMPERATURE,
    AGENT_MAX_TOKENS,
)
from src.models import ExtractionResult, ClassificationResult
from src.logger import logger


def build_extractor_prompt(
    ticket_text: str,
    classification: ClassificationResult,
) -> str:
    """Build the prompt used by the extraction LLM."""

    return f"""
You are a customer support ticket information extraction agent.

Customer message:
{ticket_text}

Classification:
- Ticket type: {classification.ticket_type}
- Confidence: {classification.confidence}
- Reasoning: {classification.reasoning}

Return only valid JSON using exactly this structure:

{{
    "priority": "LOW",
    "sentiment": "NEUTRAL",
    "key_issues": ["issue 1", "issue 2"],
    "customer_details": {{}}
}}

Rules:
- Priority must be one of: LOW, MEDIUM, HIGH, URGENT.
- Sentiment must be one of: POSITIVE, NEUTRAL, NEGATIVE.
- key_issues must be a JSON list.
- customer_details must be a JSON object.
- Do not include markdown, code fences, or text outside the JSON object.
"""


def extract_ticket_details(
    ticket_text: str,
    classification: ClassificationResult,
) -> ExtractionResult:
    prompt = build_extractor_prompt(
        ticket_text,
        classification,
    )

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Extractor returned an empty response.")

        data = json.loads(content)

        return ExtractionResult(
            priority=data["priority"],
            sentiment=data["sentiment"],
            key_issues=data.get("key_issues", []),
            customer_details=data.get("customer_details", {}),
        )

    except Exception as e:
        logger.error(f"Extraction failed: {e}")

        return ExtractionResult(
            priority="MEDIUM",
            sentiment="NEUTRAL",
            key_issues=["Unable to extract ticket details"],
            customer_details={},
        )