# Classifier Tool
# ===============
# STEP 1: Classify what type of issue this is.
# 
# Example:
#   Input: "I can't log into my account"
#   Output: "LOGIN_BUG"
#
# This tool uses the LLM to understand the type of issue.

from openai import OpenAI
from src.config import OPENAI_API_KEY, OPENAI_MODEL, AGENT_TEMPERATURE, AGENT_MAX_TOKENS
from src.models import ClassificationResult
from src.logger import logger


def classify_ticket(ticket_text: str) -> ClassificationResult:
    """
    Classify what type of issue a ticket is.
    
    This is STEP 1 in the agent pipeline.
    
    Args:
        ticket_text: The customer's ticket message
    
    Returns:
        ClassificationResult with the ticket type and confidence
    
    Example:
        >>> result = classify_ticket("I can't log in")
        >>> print(result.ticket_type)
        'LOGIN_BUG'
    """
    
    # Initialize the OpenAI client
    # This is how we connect to OpenAI's API
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Step 1a: Create the prompt
    # This is what we'll send to the LLM
    # We're asking it to classify the ticket
    prompt = f"""
    You are a customer support ticket classifier.
    Your job is to read a customer's message and classify what type of issue it is.
    
    Classify the ticket into ONE of these categories:
    - LOGIN_BUG: Customer can't log into their account
    - BILLING_ISSUE: Payment, subscription, or billing problem
    - FEATURE_REQUEST: Customer wants a new feature
    - GENERAL_QUESTION: Customer asking a question
    - PERFORMANCE_ISSUE: System is slow or lagging
    - OTHER: Doesn't fit other categories
    
    Customer Ticket:
    \"{ticket_text}\"
    
    Respond with ONLY the category name (e.g., LOGIN_BUG), nothing else.
    """
    
    try:
        # Step 1b: Call the LLM
        # Send our prompt to OpenAI and get a response
        logger.step(
            "CLASSIFY",
            input_data=prompt,
            output_data="(waiting for LLM response...)"
        )
        
        response = client.chat.completions.create(
            # Which model to use
            model=OPENAI_MODEL,
            
            # The message to send
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            
            # Temperature controls randomness
            # Lower = more consistent, Higher = more creative
            temperature=AGENT_TEMPERATURE,
            
            # Max tokens limits response length
            max_tokens=AGENT_MAX_TOKENS,
        )
        
        # Step 1c: Extract the response
        # The LLM returned a response object
        # We need to pull out the actual text
        classification = response.choices[0].message.content.strip()
        
        # Log what the LLM returned
        logger.debug(
            f"LLM Classification Response: {classification}",
            {"raw_response": response.model_dump()}
        )
        
        # Step 1d: Create and return the result
        # Wrap the classification in a ClassificationResult object
        result = ClassificationResult(
            ticket_type=classification,
            confidence=0.85,  # We'll set this to 0.85 (80% confident)
            reasoning=f"Classified as {classification} based on LLM analysis"
        )
        
        logger.success(f"Ticket classified as: {classification}")
        return result
    
    except Exception as e:
        # If something goes wrong, log the error
        logger.error(f"Classification failed: {str(e)}", e)
        
        # Return a default classification
        return ClassificationResult(
            ticket_type="OTHER",
            confidence=0.0,
            reasoning=f"Classification failed: {str(e)}"
        )
