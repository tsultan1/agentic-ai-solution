# Router Tool
# ===========
# STEP 3: Route the ticket to the right department.
#
# Example:
#   Input: Classification=LOGIN_BUG, Priority=URGENT
#   Output: Department=TECH_SUPPORT
#
# This tool uses the LLM plus rules to route tickets.

from openai import OpenAI
from src.config import (
    OPENAI_API_KEY, OPENAI_MODEL, AGENT_TEMPERATURE, AGENT_MAX_TOKENS,
    VALID_DEPARTMENTS
)
from src.models import RoutingResult, ClassificationResult, ExtractionResult
from src.logger import logger


def route_ticket(
    classification: ClassificationResult,
    extraction: ExtractionResult
) -> RoutingResult:
    """
    Route a ticket to the appropriate department.
    
    This is STEP 3 in the agent pipeline.
    Uses results from STEP 1 (classification) and STEP 2 (extraction).
    
    Args:
        classification: Result from STEP 1 (ticket type)
        extraction: Result from STEP 2 (priority, sentiment, issues)
    
    Returns:
        RoutingResult with the destination department
    
    Example:
        >>> classification = ClassificationResult(ticket_type="LOGIN_BUG")
        >>> extraction = ExtractionResult(priority="URGENT", sentiment="ANGRY")
        >>> result = route_ticket(classification, extraction)
        >>> print(result.department)
        'TECH_SUPPORT'
    """
    
    # Initialize OpenAI client
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Create the prompt
    # Include info from previous steps to help routing decision
    departments_list = ", ".join(VALID_DEPARTMENTS)
    
    prompt = f"""
    You are a ticket router. Your job is to decide which department should handle this ticket.
    
    Information about the ticket:
    - Type: {classification.ticket_type}
    - Priority: {extraction.priority}
    - Sentiment: {extraction.sentiment}
    - Key Issues: {', '.join(extraction.key_issues)}
    
    Available departments:
    {departments_list}
    
    Route this ticket to the BEST department.
    
    Routing rules:
    - LOGIN_BUG + URGENT = URGENT_SUPPORT
    - LOGIN_BUG + not urgent = TECH_SUPPORT
    - BILLING_ISSUE = BILLING_SUPPORT
    - FEATURE_REQUEST = FEATURE_REQUEST
    - PERFORMANCE_ISSUE = TECH_SUPPORT
    - GENERAL_QUESTION = GENERAL_SUPPORT
    - DEFAULT = GENERAL_SUPPORT
    
    Respond with ONLY the department name (e.g., TECH_SUPPORT), nothing else.
    """
    
    try:
        # Call the LLM
        logger.step(
            "ROUTE",
            input_data=prompt,
            output_data="(waiting for LLM response...)"
        )
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )
        
        # Extract the department
        department = response.choices[0].message.content.strip()
        
        # Validate the department
        # Make sure the LLM returned a valid department name
        if department not in VALID_DEPARTMENTS:
            logger.error(
                f"Invalid department returned: {department}. "
                f"Valid departments: {VALID_DEPARTMENTS}"
            )
            # Fall back to GENERAL_SUPPORT if invalid
            department = "GENERAL_SUPPORT"
        
        # Determine if escalation is needed
        # If priority is URGENT, flag for escalation
        escalation_needed = extraction.priority == "URGENT"
        
        # Create and return the result
        result = RoutingResult(
            department=department,
            reasoning=f"Routed {classification.ticket_type} with {extraction.priority} priority to {department}",
            escalation_needed=escalation_needed
        )
        
        logger.success(f"Ticket routed to: {department}")
        if escalation_needed:
            logger.info("⚠️  Escalation needed due to URGENT priority")
        
        return result
    
    except Exception as e:
        # If something goes wrong, log the error
        logger.error(f"Routing failed: {str(e)}", e)
        
        # Return default routing
        return RoutingResult(
            department="GENERAL_SUPPORT",
            reasoning=f"Routing failed: {str(e)}",
            escalation_needed=extraction.priority == "URGENT"
        )
