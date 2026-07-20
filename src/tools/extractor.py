# Extractor Tool
# ==============
# STEP 2: Extract important information from the ticket.
#
# Example:
#   Input: "I can't log in and I have a meeting in 1 hour!"
#   Output: {
#       "priority": "URGENT",
#       "sentiment": "FRUSTRATED",
#       "key_issues": ["login failure", "time pressure"]
#   }
#
# This tool uses the LLM to pull out important details.

from openai import OpenAI
from src.config import OPENAI_API_KEY, OPENAI_MODEL, AGENT_TEMPERATURE, AGENT_MAX_TOKENS
from src.models import ExtractionResult, ClassificationResult
from src.logger import logger


def extract_ticket_details(
    ticket_text: str,
    classification: ClassificationResult
) -> ExtractionResult:
    """
    Extract important details from a ticket.
    
    This is STEP 2 in the agent pipeline.
    Uses the classification from STEP 1 to help with extraction.
    
    Args:
        ticket_text: The customer's ticket message
        classification: The result from STEP 1 (what type of issue is it)
    
    Returns:
        ExtractionResult with priority, sentiment, and key issues
    
    Example:
        >>> classification = ClassificationResult(ticket_type="LOGIN_BUG")
        >>> result = extract_ticket_details("I can't log in!", classification)
        >>> print(result.priority)
        'HIGH'
    """
    
    # Initialize OpenAI client
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Create the prompt
    # Notice we include the classification from STEP 1
    # This helps the LLM make better decisions
    prompt = f"""
    You are extracting important information from a customer support ticket.
    
    The ticket has been classified as: {classification.ticket_type}
    
    From this ticket, extract:
    1. PRIORITY: Is this LOW, MEDIUM, HIGH, or URGENT?
    2. SENTIMENT: How upset is the customer? (CALM, NEUTRAL, FRUSTRATED, ANGRY)
    3. KEY ISSUES: What are the 2-3 main problems mentioned?
    
    Customer Ticket:
    \"{ticket_text}\"
    
    Respond in this format:
    PRIORITY: [HIGH/MEDIUM/LOW/URGENT]
    SENTIMENT: [CALM/NEUTRAL/FRUSTRATED/ANGRY]
    KEY_ISSUES: [issue1, issue2, issue3]
    """
    
    try:
        # Call the LLM
        logger.step(
            "EXTRACT",
            input_data=prompt,
            output_data="(waiting for LLM response...)"
        )
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS,
        )
        
        # Extract the response text
        extraction_text = response.choices[0].message.content.strip()
        
        # Parse the response
        # The LLM formatted it as:
        # PRIORITY: HIGH
        # SENTIMENT: FRUSTRATED
        # KEY_ISSUES: [issue1, issue2]
        # We need to extract these values
        
        priority = "MEDIUM"  # Default
        sentiment = "NEUTRAL"  # Default
        key_issues = []  # Default
        
        # Parse each line of the response
        for line in extraction_text.split('\n'):
            line = line.strip()
            
            # Extract priority
            if line.startswith('PRIORITY:'):
                priority = line.replace('PRIORITY:', '').strip()
            
            # Extract sentiment
            elif line.startswith('SENTIMENT:'):
                sentiment = line.replace('SENTIMENT:', '').strip()
            
            # Extract key issues
            elif line.startswith('KEY_ISSUES:'):
                # Remove brackets and split by comma
                issues_str = line.replace('KEY_ISSUES:', '').strip()
                issues_str = issues_str.strip('[]')  # Remove [ and ]
                key_issues = [i.strip() for i in issues_str.split(',')]
        
        # Create and return the result
        result = ExtractionResult(
            priority=priority,
            sentiment=sentiment,
            key_issues=key_issues,
            customer_details={
                "classification": classification.ticket_type,
                "raw_extraction": extraction_text
            }
        )
        
        logger.success(
            f"Extracted: Priority={priority}, Sentiment={sentiment}, Issues={key_issues}"
        )
        return result
    
    except Exception as e:
        # If something goes wrong, log the error
        logger.error(f"Extraction failed: {str(e)}", e)
        
        # Return default extraction
        return ExtractionResult(
            priority="MEDIUM",
            sentiment="NEUTRAL",
            key_issues=[],
            customer_details={"error": str(e)}
        )
