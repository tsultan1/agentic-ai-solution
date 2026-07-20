# Responder Tool
# ==============
# STEP 4: Generate a helpful response to send to the customer.
#
# Example:
#   Input: Classification=LOGIN_BUG, Priority=URGENT, Department=TECH_SUPPORT
#   Output: "We understand this is urgent. Our tech team is investigating now..."
#
# This tool uses the LLM to draft a professional response.

from openai import OpenAI
from src.config import OPENAI_API_KEY, OPENAI_MODEL, AGENT_TEMPERATURE, AGENT_MAX_TOKENS
from src.models import ResponseResult, ClassificationResult, ExtractionResult, RoutingResult
from src.logger import logger


def generate_response(
    ticket_text: str,
    classification: ClassificationResult,
    extraction: ExtractionResult,
    routing: RoutingResult
) -> ResponseResult:
    """
    Generate a helpful response to send to the customer.
    
    This is STEP 4 in the agent pipeline.
    Uses results from all previous steps.
    
    Args:
        ticket_text: The original customer message
        classification: Result from STEP 1 (ticket type)
        extraction: Result from STEP 2 (priority, sentiment)
        routing: Result from STEP 3 (which department)
    
    Returns:
        ResponseResult with the drafted response
    
    Example:
        >>> result = generate_response(
        ...     ticket_text="I can't log in!",
        ...     classification=ClassificationResult(ticket_type="LOGIN_BUG"),
        ...     extraction=ExtractionResult(priority="URGENT"),
        ...     routing=RoutingResult(department="TECH_SUPPORT")
        ... )
        >>> print(result.response)
        'We understand this is urgent...'
    """
    
    # Initialize OpenAI client
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Determine the tone based on sentiment
    # If customer is angry, be extra professional and apologetic
    if extraction.sentiment in ["ANGRY", "FRUSTRATED"]:
        tone = "APOLOGETIC"  # Be sorry and helpful
        tone_instruction = "Be empathetic, apologize for the inconvenience, and assure them we're fixing it."
    else:
        tone = "PROFESSIONAL"  # Just be helpful
        tone_instruction = "Be professional and helpful."
    
    # Create the prompt
    prompt = f"""
    You are a customer support representative drafting a response to a ticket.
    
    Ticket Information:
    - Customer Message: \"{ticket_text}\"
    - Issue Type: {classification.ticket_type}
    - Priority: {extraction.priority}
    - Customer Sentiment: {extraction.sentiment}
    - Assigned to: {routing.department}
    
    Draft a response that:
    1. {tone_instruction}
    2. Acknowledges their issue
    3. Explains what we're doing to help
    4. Provides a time estimate for resolution
    5. Offers next steps
    
    Keep it to 3-4 sentences. Be concise.
    """
    
    try:
        # Call the LLM
        logger.step(
            "RESPOND",
            input_data=prompt,
            output_data="(waiting for LLM response...)"
        )
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )
        
        # Extract the response
        response_text = response.choices[0].message.content.strip()
        
        # Estimate resolution time based on priority
        if extraction.priority == "URGENT":
            estimated_time = "15-30 minutes"
        elif extraction.priority == "HIGH":
            estimated_time = "1-2 hours"
        elif extraction.priority == "MEDIUM":
            estimated_time = "4-8 hours"
        else:  # LOW
            estimated_time = "1-2 business days"
        
        # Create and return the result
        result = ResponseResult(
            response=response_text,
            tone=tone,
            estimated_resolution_time=estimated_time
        )
        
        logger.success("Response generated successfully")
        return result
    
    except Exception as e:
        # If something goes wrong, log the error
        logger.error(f"Response generation failed: {str(e)}", e)
        
        # Return a default response
        default_response = (
            "Thank you for contacting us. "
            "We've received your ticket and our team is looking into it. "
            "We'll get back to you as soon as possible."
        )
        
        return ResponseResult(
            response=default_response,
            tone="PROFESSIONAL",
            estimated_resolution_time="Unknown"
        )
