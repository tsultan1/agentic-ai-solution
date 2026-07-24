# Router Tool
# ===========
# STEP 3: Route the ticket to the correct department.
"""
Routing tool — Step 3 of the agent workflow.

Uses the classification and extracted ticket details to select one approved
support department. Invalid LLM results fall back to GENERAL_SUPPORT.
"""

from src.llm_client import client
from src.config import (
    OPENAI_MODEL,
    AGENT_TEMPERATURE,
    VALID_DEPARTMENTS,
)
from src.models import (
    RoutingResult,
    ClassificationResult,
    ExtractionResult,
)
from src.logger import logger


def build_router_prompt(
    ticket_text: str,
    classification: ClassificationResult,
    extraction: ExtractionResult,
) -> str:
    """Build the prompt used by the routing LLM."""

    departments_list = ", ".join(VALID_DEPARTMENTS)

    return f"""
You are an AI customer-support ticket router.

Review the customer message and the results from the previous
processing steps. Select the single best department to handle the ticket.

Original customer message:
{ticket_text}

Classification result:
- Ticket type: {classification.ticket_type}
- Confidence: {classification.confidence}
- Classification reasoning: {classification.reasoning}

Extracted details:
- Priority: {extraction.priority}
- Sentiment: {extraction.sentiment}
- Key issues: {", ".join(extraction.key_issues)}

Available departments:
{departments_list}

Department guidance:
- TECH_SUPPORT:
  Software bugs, crashes, system failures, performance problems,
  integrations, or other technical issues.

- ACCOUNT_ACCESS:
  Login problems, password resets, locked accounts, permissions,
  authentication, or account-access issues.

- BILLING_SUPPORT:
  Incorrect charges, duplicate payments, refunds, invoices,
  subscriptions, or payment problems.

- PRODUCT_SUPPORT:
  Questions about product usage, setup, functionality,
  existing features, or feature requests.

- SALES_SUPPORT:
  Pricing questions, upgrades, purchasing, plans,
  demos, or pre-sales questions.

- SECURITY_FRAUD:
  Suspicious activity, compromised accounts, unauthorized access,
  fraud, phishing, or security concerns.

- GENERAL_SUPPORT:
  General questions that do not clearly belong to another department.

Priority determines escalation, not the department.

Respond with only one valid department name.
Do not include an explanation or additional text.
"""


def route_ticket(
    ticket_text: str,
    classification: ClassificationResult,
    extraction: ExtractionResult,
) -> RoutingResult:
    """Route a ticket to the appropriate department."""

    prompt = build_router_prompt(
        ticket_text,
        classification,
        extraction,
    )

    try:
        logger.step(
            "ROUTE",
            input_data=prompt,
            output_data="(waiting for LLM response...)",
        )

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=AGENT_TEMPERATURE,
            max_tokens=50,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Router returned an empty response.")

        department = content.strip().upper()
        department = department.replace("`", "").strip()

        if department not in VALID_DEPARTMENTS:
            logger.error(
                f"Invalid department returned: {department}. "
                f"Valid departments: {VALID_DEPARTMENTS}"
            )
            department = "GENERAL_SUPPORT"

        escalation_needed = extraction.priority.upper() == "URGENT"

        result = RoutingResult(
            department=department,
            reasoning=(
                f"Routed {classification.ticket_type} with "
                f"{extraction.priority} priority to {department}"
            ),
            escalation_needed=escalation_needed,
        )

        logger.success(f"Ticket routed to: {department}")

        if escalation_needed:
            logger.info(
                "Escalation needed due to URGENT priority"
            )

        return result

    except Exception as e:
        logger.error(f"Routing failed: {e}", e)

        return RoutingResult(
            department="GENERAL_SUPPORT",
            reasoning=f"Routing failed: {e}",
            escalation_needed=(
                extraction.priority.upper() == "URGENT"
            ),
        )