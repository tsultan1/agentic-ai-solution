"""
Application entry point and demonstration script.

Creates sample tickets, sends them through the SupportTicketAgent, displays
the decisions, and saves results and logs as JSON files.
"""
from datetime import datetime, timezone

from src.models import Ticket
from src.agent import SupportTicketAgent
from src.logger import logger


def print_result(result) -> None:
    """Display the agent's final processing result."""

    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)

    if not result.success:
        print(f"❌ Processing failed: {result.error_message}")
        return

    print("\n📝 ORIGINAL TICKET:")
    print(f"   {result.ticket.text}")

    print("\n🏷️ CLASSIFICATION:")
    print(f"   Type: {result.classification.ticket_type}")
    print(
        f"   Confidence: "
        f"{result.classification.confidence * 100:.0f}%"
    )

    print("\n📊 EXTRACTION:")
    print(f"   Priority: {result.extraction.priority}")
    print(f"   Sentiment: {result.extraction.sentiment}")
    print(f"   Key Issues: {', '.join(result.extraction.key_issues)}")

    print("\n🏢 ROUTING:")
    print(f"   Department: {result.routing.department}")
    print(f"   Escalation Needed: {result.routing.escalation_needed}")

    print("\n💬 RESPONSE:")
    print(f"   {result.response.response}")
    print(
        f"   Estimated Resolution: "
        f"{result.response.estimated_resolution_time}"
    )

    print(
        f"\n⏱️ PROCESSING TIME: "
        f"{result.processing_time_seconds:.2f} seconds"
    )

    print("\n" + "=" * 70)


def get_ticket_from_user() -> Ticket:
    """Collect one customer-support ticket from the console."""

    print("\n" + "=" * 70)
    print("ENTER CUSTOMER SUPPORT TICKET")
    print("=" * 70)

    ticket_text = input("Describe the customer issue: ").strip()
    customer_id = input("Enter customer ID (optional): ").strip()

    if not ticket_text:
        raise ValueError("Ticket description cannot be empty.")

    return Ticket(
        text=ticket_text,
        customer_id=customer_id or "UNKNOWN",
        timestamp=datetime.now(timezone.utc).isoformat()
    )


def main() -> None:
    """Create the agent and process one user-entered ticket."""

    print("\n" + "#" * 70)
    print("# AGENTIC AI CUSTOMER SUPPORT TICKET PROCESSOR")
    print("#" * 70)

    try:
        print("\n🚀 Initializing agent...")
        agent = SupportTicketAgent()

        ticket = get_ticket_from_user()

        print("\n🤖 Processing ticket through the AI workflow...")

        result = agent.process_ticket(ticket)

        print_result(result)

        logger.save_logs()
        logger.print_summary()

    except ValueError as error:
        print(f"\n❌ Invalid input: {error}")

    except KeyboardInterrupt:
        print("\n\nProcessing cancelled by user.")

    except Exception as error:
        print(f"\n❌ Processing failed: {error}")


if __name__ == "__main__":
    main()