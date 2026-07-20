# Data Models
# ===========
# These are the data structures (templates) that we use throughout the agent.
# They define what information we collect and pass between steps.

from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict


# ============================================
# Ticket Model
# ============================================
# This represents a customer support ticket.
# It's the INPUT to our agent.

@dataclass
class Ticket:
    """
    A customer support ticket.
    
    Attributes:
        text: The actual message from the customer (e.g., "I can't log in")
        customer_id: (Optional) Who submitted this ticket
        timestamp: (Optional) When was it submitted
    """
    text: str                           # The ticket message
    customer_id: Optional[str] = None   # Who is this from?
    timestamp: Optional[str] = None     # When was it submitted?


# ============================================
# Intermediate Results
# ============================================
# These models hold the results from each step of the agent.

@dataclass
class ClassificationResult:
    """
    Result from STEP 1: Classification
    Tells us what type of issue this is.
    """
    ticket_type: str              # e.g., "LOGIN_BUG"
    confidence: float = 0.8       # How confident is the LLM? (0.0 to 1.0)
    reasoning: str = ""           # Why did it classify it this way?


@dataclass
class ExtractionResult:
    """
    Result from STEP 2: Extraction
    Important details pulled from the ticket.
    """
    priority: str                 # e.g., "URGENT" or "LOW"
    sentiment: str                # How upset is the customer? (e.g., "ANGRY", "NEUTRAL")
    key_issues: list = None       # What are the main problems?
    customer_details: Dict[str, Any] = None  # Any other important info

    def __post_init__(self):
        # Initialize empty lists/dicts if not provided
        if self.key_issues is None:
            self.key_issues = []
        if self.customer_details is None:
            self.customer_details = {}


@dataclass
class RoutingResult:
    """
    Result from STEP 3: Routing
    Tells us which department should handle this.
    """
    department: str               # e.g., "TECH_SUPPORT"
    reasoning: str = ""           # Why this department?
    escalation_needed: bool = False  # Does this need higher-level attention?


@dataclass
class ResponseResult:
    """
    Result from STEP 4: Response Generation
    The drafted response to send to the customer.
    """
    response: str                 # The actual response text
    tone: str = "PROFESSIONAL"   # Tone of the response
    estimated_resolution_time: str = ""  # How long until resolution?


# ============================================
# Final Agent Result
# ============================================
# This is what the agent returns at the end.
# It contains all the information from all steps.

@dataclass
class AgentResult:
    """
    The final output from the agent.
    Contains all decisions made during processing.
    """
    # Original input
    ticket: Ticket
    
    # Results from each step
    classification: ClassificationResult
    extraction: ExtractionResult
    routing: RoutingResult
    response: ResponseResult
    
    # Metadata
    processing_time_seconds: float = 0.0  # How long did this take?
    success: bool = True                  # Did it complete without errors?
    error_message: Optional[str] = None   # If it failed, what was the error?
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the result to a dictionary.
        Useful for logging, saving to database, etc.
        """
        return asdict(self)


# ============================================
# Helper Function
# ============================================

def create_empty_result(ticket: Ticket) -> AgentResult:
    """
    Create an empty AgentResult with default values.
    Useful when you need to initialize the result structure.
    """
    return AgentResult(
        ticket=ticket,
        classification=ClassificationResult(ticket_type="UNKNOWN"),
        extraction=ExtractionResult(priority="MEDIUM", sentiment="NEUTRAL"),
        routing=RoutingResult(department="GENERAL_SUPPORT"),
        response=ResponseResult(response=""),
        success=False,
    )
