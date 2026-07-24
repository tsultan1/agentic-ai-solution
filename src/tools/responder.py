# Responder Tool
# ==============
# STEP 4: Generate a helpful response for the customer.
"""
Response-generation tool — Step 4 of the agent workflow.

Uses the original ticket and all previous agent decisions to draft a concise,
professional customer response.
"""
from src.llm_client import client
from src.config import (
    OPENAI_MODEL,
    AGENT_TEMPERATURE,
    AGENT_MAX_TOKENS,
)
from src.models import (
    ResponseResult,
    ClassificationResult,
    ExtractionResult,
    RoutingResult,
)
from src.logger import logger


def build_response_prompt(
    ticket_text: str,
    classification: ClassificationResult,
    extraction: ExtractionResult,
    routing: RoutingResult,
) -> str:
    """Build the prompt used by the response-generation LLM."""

    if extraction.sentiment in ["ANGRY", "FRUSTRATED", "NEGATIVE"]:
        tone_instruction = (
            "Be empathetic and apologize for the inconvenience."
        )
    else:
        tone_instruction = "Be professional, clear, and helpful."

    return f"""
You are a customer support representative drafting a response to a ticket.

Ticket information:
- Customer message: {ticket_text}
- Issue type: {classification.ticket_type}
- Priority: {extraction.priority}
- Customer sentiment: {extraction.sentiment}
- Key issues: {", ".join(extraction.key_issues)}
- Assigned department: {routing.department}
- Escalation needed: {routing.escalation_needed}

Response requirements:
1. {tone_instruction}
2. Acknowledge the customer's issue.
3. Explain that the appropriate team will review the issue.
4. Do not promise that an action has already occurred.
5. Provide clear next steps when appropriate.
6. Keep the response concise.

Return only the customer response.
"""


def generate_response(
    ticket_text: str,
    classification: ClassificationResult,
    extraction: ExtractionResult,
    routing: RoutingResult,
) -> ResponseResult:
    """Generate the final customer-support response."""

    prompt = build_response_prompt(
        ticket_text,
        classification,
        extraction,
        routing,
    )

    try:
        logger.step(
            "RESPOND",
            input_data=prompt,
            output_data="(waiting for LLM response...)",
        )

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )

        response_text = response.choices[0].message.content

        if not response_text:
            raise ValueError("Responder returned an empty response.")

        if extraction.sentiment in ["ANGRY", "FRUSTRATED", "NEGATIVE"]:
            tone = "APOLOGETIC"
        else:
            tone = "PROFESSIONAL"

        priority = extraction.priority.upper()

        if priority == "URGENT":
            estimated_time = "15-30 minutes"
        elif priority == "HIGH":
            estimated_time = "1-2 hours"
        elif priority == "MEDIUM":
            estimated_time = "4-8 hours"
        else:
            estimated_time = "1-2 business days"

        result = ResponseResult(
            response=response_text.strip(),
            tone=tone,
            estimated_resolution_time=estimated_time,
        )

        logger.success("Response generated successfully")
        return result

    except Exception as e:
        logger.error(f"Response generation failed: {e}", e)

        return ResponseResult(
            response=(
                "Thank you for contacting us. "
                "We have received your ticket, and the appropriate team "
                "will review the issue. We will follow up as soon as "
                "additional information is available."
            ),
            tone="PROFESSIONAL",
            estimated_resolution_time="Unknown",
        )