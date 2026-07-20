# Agent Orchestrator
# ==================
# This is the BRAIN of the system.
# It orchestrates (coordinates) all the tools to process a ticket.
#
# The agent is like a manager that:
# 1. Classifies the ticket
# 2. Extracts important info
# 3. Routes it to the right department
# 4. Generates a response
#
# Each step builds on the previous step.

import time
from typing import Optional
from src.models import Ticket, AgentResult, create_empty_result
from src.logger import logger
from src.tools.classifier import classify_ticket
from src.tools.extractor import extract_ticket_details
from src.tools.router import route_ticket
from src.tools.responder import generate_response


class SupportTicketAgent:
    """
    The main agent that processes support tickets.
    
    This agent processes a ticket through 4 steps:
    1. Classify - What type of issue?
    2. Extract - What are the details?
    3. Route - Which department?
    4. Respond - What should we say?
    
    Example usage:
        agent = SupportTicketAgent()
        ticket = Ticket(text="I can't log in!")
        result = agent.process_ticket(ticket)
        print(result.routing.department)  # Where it was routed
    """
    
    def __init__(self):
        """
        Initialize the agent.
        Nothing special here - just sets up the agent.
        """
        logger.info("🤖 Support Ticket Agent initialized")
    
    def process_ticket(self, ticket: Ticket) -> AgentResult:
        """
        Process a support ticket through all 4 steps.
        
        This is the main function you call to process a ticket.
        
        Args:
            ticket: The customer's ticket (contains the message text)
        
        Returns:
            AgentResult: The final result with all decisions made
        
        Example:
            >>> agent = SupportTicketAgent()
            >>> ticket = Ticket(text="I can't log in!")
            >>> result = agent.process_ticket(ticket)
            >>> print(f"Routed to: {result.routing.department}")
            'Routed to: TECH_SUPPORT'
        """
        
        # Record the start time (for debugging - measure how long this takes)
        start_time = time.time()
        
        # Log that we're starting
        logger.info(
            f"Processing ticket: {ticket.text[:50]}...",
            {"customer_id": ticket.customer_id}
        )
        
        # Create an empty result to fill in
        result = create_empty_result(ticket)
        
        try:
            # ============================================
            # STEP 1: CLASSIFY
            # ============================================
            # Determine what type of issue this is.
            # 
            # This is the first decision the agent makes.
            # It reads the ticket and understands:
            #   - Is this a bug?
            #   - Is this a billing question?
            #   - Is this a feature request?
            # Etc.
            #
            logger.info("\n🔍 STEP 1: CLASSIFY - Determining ticket type...")
            result.classification = classify_ticket(ticket.text)
            
            # Check if classification succeeded
            if not result.classification.ticket_type:
                raise Exception("Classification returned empty result")
            
            # ============================================
            # STEP 2: EXTRACT
            # ============================================
            # Pull out important details from the ticket.
            #
            # Now that we know the TYPE of issue,
            # we extract important information:
            #   - How urgent is this? (URGENT, HIGH, MEDIUM, LOW)
            #   - How upset is the customer? (ANGRY, FRUSTRATED, CALM, etc.)
            #   - What are the key problems mentioned?
            #
            # We pass the classification from STEP 1 to help this step.
            #
            logger.info("\n📋 STEP 2: EXTRACT - Pulling out important details...")
            result.extraction = extract_ticket_details(
                ticket.text,
                result.classification  # ← Use result from STEP 1
            )
            
            # Check if extraction succeeded
            if not result.extraction.priority:
                raise Exception("Extraction returned empty result")
            
            # ============================================
            # STEP 3: ROUTE
            # ============================================
            # Send it to the right department.
            #
            # Now we decide which team should handle this.
            # We use:
            #   - The classification from STEP 1 (what type of issue)
            #   - The extraction from STEP 2 (priority, sentiment, etc.)
            #
            # The agent decides:
            #   - Should TECH_SUPPORT handle this?
            #   - Or BILLING_SUPPORT?
            #   - Or URGENT_SUPPORT?
            #
            logger.info("\n🏢 STEP 3: ROUTE - Sending to appropriate department...")
            result.routing = route_ticket(
                result.classification,  # ← Use result from STEP 1
                result.extraction       # ← Use result from STEP 2
            )
            
            # Check if routing succeeded
            if not result.routing.department:
                raise Exception("Routing returned empty result")
            
            # ============================================
            # STEP 4: RESPOND
            # ============================================
            # Generate a helpful response.
            #
            # Finally, we draft a response to send to the customer.
            # We use ALL the information from previous steps:
            #   - Classification (what type of issue)
            #   - Extraction (priority, sentiment, etc.)
            #   - Routing (which department is handling it)
            #
            # The response is professional, empathetic,
            # and tailored to the customer's situation.
            #
            logger.info("\n✏️  STEP 4: RESPOND - Generating helpful response...")
            result.response = generate_response(
                ticket.text,
                result.classification,  # ← Use result from STEP 1
                result.extraction,      # ← Use result from STEP 2
                result.routing          # ← Use result from STEP 3
            )
            
            # Check if response generation succeeded
            if not result.response.response:
                raise Exception("Response generation returned empty result")
            
            # ============================================
            # SUCCESS!
            # ============================================
            # All steps completed successfully.
            result.success = True
            result.error_message = None
            
            logger.success("\n✅ Ticket processing completed successfully!")
        
        except Exception as e:
            # If anything goes wrong, log the error
            logger.error(f"Agent processing failed: {str(e)}", e)
            result.success = False
            result.error_message = str(e)
        
        finally:
            # Calculate processing time
            # This shows how long the entire process took
            end_time = time.time()
            result.processing_time_seconds = round(end_time - start_time, 2)
            
            # Log final stats
            logger.info(
                f"\nProcessing took {result.processing_time_seconds} seconds",
                {
                    "success": result.success,
                    "department": result.routing.department if result.success else "N/A",
                    "priority": result.extraction.priority if result.success else "N/A"
                }
            )
        
        # Return the final result
        # This contains everything about how the ticket was processed
        return result
