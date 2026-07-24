"""
Orchestrates the controlled support-ticket workflow.

The agent runs classification, extraction, routing, and response generation
in sequence. Each step receives information produced by earlier steps.
"""

import time

from src.models import Ticket, AgentResult, create_empty_result
from src.logger import logger
from src.tools.classifier import classify_ticket
from src.tools.extractor import extract_ticket_details
from src.tools.router import route_ticket
from src.tools.responder import generate_response


class SupportTicketAgent:
    """ Coordinates all ticket-processing tools.

    Workflow:
        1. Classify the issue.
        2. Extract priority, sentiment, and key issues.
        3. Select the appropriate department.
        4. Generate a customer response."""

    def __init__(self):
        logger.info("🤖 Support Ticket Agent initialized")

    def process_ticket(self, ticket: Ticket) -> AgentResult:
        """Process a support ticket through all four agent steps."""

        start_time = time.time()

        logger.info(
            f"Processing ticket: {ticket.text[:50]}...",
            {"customer_id": ticket.customer_id},
        )

        result = create_empty_result(ticket)

        try:
            logger.info(
                "\n🔍 STEP 1: CLASSIFY - Determining ticket type..."
            )

            result.classification = classify_ticket(ticket.text)

            if not result.classification.ticket_type:
                raise ValueError(
                    "Classifier returned an empty ticket type."
                )

            logger.info(
                "\n📋 STEP 2: EXTRACT - Pulling out important details..."
            )

            result.extraction = extract_ticket_details(
                ticket.text,
                result.classification,
            )

            if not result.extraction.priority:
                raise ValueError(
                    "Extractor returned an empty priority."
                )

            logger.info(
                "\n🏢 STEP 3: ROUTE - Sending to appropriate department..."
            )

            result.routing = route_ticket(
                ticket.text,
                result.classification,
                result.extraction,
            )

            if not result.routing.department:
                raise ValueError(
                    "Router returned an empty department."
                )

            logger.info(
                "\n✏️ STEP 4: RESPOND - Generating helpful response..."
            )

            result.response = generate_response(
                ticket.text,
                result.classification,
                result.extraction,
                result.routing,
            )

            if not result.response.response:
                raise ValueError(
                    "Responder returned an empty response."
                )

            result.success = True
            result.error_message = None

            logger.success(
                "\n✅ Ticket processing completed successfully!"
            )

        except Exception as e:
            logger.error(f"Agent processing failed: {e}", e)
            result.success = False
            result.error_message = str(e)

        finally:
            result.processing_time_seconds = round(
                time.time() - start_time,
                2,
            )

            logger.info(
                f"\nProcessing took "
                f"{result.processing_time_seconds} seconds",
                {
                    "success": result.success,
                    "department": (
                        result.routing.department
                        if result.success
                        else "N/A"
                    ),
                    "priority": (
                        result.extraction.priority
                        if result.success
                        else "N/A"
                    ),
                },
            )

        return result