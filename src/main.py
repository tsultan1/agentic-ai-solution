# Main Entry Point
# ================
# This is where everything starts!
# 
# This script shows how to use the Support Ticket Agent.
# You can run this to see the agent in action.
#
# To run: python src/main.py

from src.models import Ticket
from src.agent import SupportTicketAgent
from src.logger import logger
import json


def print_result(result):
    """
    Pretty print the final result.
    
    Shows all the decisions the agent made in a readable format.
    """
    print("\n" + "="*70)
    print("FINAL RESULT")
    print("="*70)
    
    if not result.success:
        print(f"❌ Processing failed: {result.error_message}")
        return
    
    print(f"\n📝 ORIGINAL TICKET:")
    print(f"   {result.ticket.text}")
    
    print(f"\n🏷️  CLASSIFICATION:")
    print(f"   Type: {result.classification.ticket_type}")
    print(f"   Confidence: {result.classification.confidence * 100:.0f}%")
    
    print(f"\n📊 EXTRACTION:")
    print(f"   Priority: {result.extraction.priority}")
    print(f"   Sentiment: {result.extraction.sentiment}")
    print(f"   Key Issues: {', '.join(result.extraction.key_issues)}")
    
    print(f"\n🏢 ROUTING:")
    print(f"   Department: {result.routing.department}")
    print(f"   Escalation Needed: {result.routing.escalation_needed}")
    
    print(f"\n💬 RESPONSE:")
    print(f"   {result.response.response}")
    print(f"   Estimated Resolution: {result.response.estimated_resolution_time}")
    
    print(f"\n⏱️  PROCESSING TIME: {result.processing_time_seconds} seconds")
    
    print("\n" + "="*70)


def main():
    """
    Main function - runs the agent example.
    """
    
    print("\n" + "#"*70)
    print("# AGENTIC AI SOLUTION - CUSTOMER SUPPORT TICKET PROCESSOR")
    print("#"*70)
    
    # ============================================
    # Step 1: Create the agent
    # ============================================
    # The agent is the "brain" that will process tickets
    print("\n🚀 Initializing agent...")
    agent = SupportTicketAgent()
    
    # ============================================
    # Step 2: Create sample tickets
    # ============================================
    # These are example tickets from customers
    # In real world, this would come from:
    #   - Email
    #   - Chat
    #   - API
    #   - Database
    # etc.
    print("\n📬 Creating sample tickets...")
    
    # Example ticket 1: Urgent login issue
    ticket1 = Ticket(
        text="I can't log into my account and I have an important meeting in 1 hour! This is costing me money!",
        customer_id="CUST-12345",
        timestamp="2024-01-15T10:30:00Z"
    )
    
    # Example ticket 2: Billing question
    ticket2 = Ticket(
        text="Why was I charged $50 twice this month? I only subscribed once.",
        customer_id="CUST-67890",
        timestamp="2024-01-15T11:00:00Z"
    )
    
    # Example ticket 3: Feature request
    ticket3 = Ticket(
        text="Could you add dark mode to your app? It would be really helpful for working at night.",
        customer_id="CUST-11111",
        timestamp="2024-01-15T11:30:00Z"
    )
    
    # ============================================
    # Step 3: Process tickets
    # ============================================
    # Now run the agent on each ticket
    
    tickets = [ticket1, ticket2, ticket3]
    results = []
    
    for i, ticket in enumerate(tickets, 1):
        print(f"\n\n{'#'*70}")
        print(f"# PROCESSING TICKET {i} OF {len(tickets)}")
        print(f"{'#'*70}")
        
        # Process the ticket through the agent
        # This runs all 4 steps: classify, extract, route, respond
        result = agent.process_ticket(ticket)
        results.append(result)
        
        # Print the result in a nice format
        print_result(result)
    
    # ============================================
    # Step 4: Save results
    # ============================================
    # Save all results to a JSON file for later analysis
    print(f"\n\n{'#'*70}")
    print("# SAVING RESULTS")
    print(f"{'#'*70}")
    
    # Convert results to dictionaries
    results_dict = [result.to_dict() for result in results]
    
    # Save to file
    with open('ticket_processing_results.json', 'w') as f:
        # Convert to JSON-friendly format
        json_safe_results = json.dumps(results_dict, indent=2, default=str)
        f.write(json_safe_results)
    
    logger.success("Results saved to: ticket_processing_results.json")
    
    # ============================================
    # Step 5: Print summary
    # ============================================
    print(f"\n\n{'#'*70}")
    print("# PROCESSING SUMMARY")
    print(f"{'#'*70}")
    
    total_tickets = len(results)
    successful = sum(1 for r in results if r.success)
    failed = sum(1 for r in results if not r.success)
    total_time = sum(r.processing_time_seconds for r in results)
    
    print(f"\n📊 Summary:")
    print(f"   Total tickets processed: {total_tickets}")
    print(f"   Successful: {successful}")
    print(f"   Failed: {failed}")
    print(f"   Total processing time: {total_time:.2f} seconds")
    print(f"   Average per ticket: {total_time/total_tickets:.2f} seconds")
    
    # Show department breakdown
    print(f"\n🏢 Department Breakdown:")
    departments = {}
    for result in results:
        if result.success:
            dept = result.routing.department
            departments[dept] = departments.get(dept, 0) + 1
    
    for dept, count in departments.items():
        print(f"   {dept}: {count}")
    
    # Save logs
    logger.save_logs()
    logger.print_summary()
    
    print(f"\n\n{'#'*70}")
    print("# ✅ AGENT RUN COMPLETE")
    print(f"{'#'*70}\n")


if __name__ == "__main__":
    # This runs when you execute: python src/main.py
    main()
