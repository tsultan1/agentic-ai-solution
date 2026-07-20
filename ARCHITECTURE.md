# Architecture Overview

## System Design

This document explains how the agentic AI solution is designed and how data flows through it.

## High-Level Flow

```
┌──────────────────────────────────┐
│  Customer Ticket                 │
│  (Raw Text Input)                │
└──────────────────┬───────────────┘
                   │
                   ↓
   ┌─────────────────────────────┐
   │   STEP 1:                   │
   │  CLASSIFY                   │
   │  (What type?)               │
   └─────────────────┬───────────┘
                     │
                     ↓
   ┌─────────────────────────────┐
   │   STEP 2:                   │
   │  EXTRACT                    │
   │  (What details?)            │
   └─────────────────┬───────────┘
                     │
                     ↓
   ┌─────────────────────────────┐
   │   STEP 3:                   │
   │  ROUTE                      │
   │  (To which team?)           │
   └─────────────────┬───────────┘
                     │
                     ↓
   ┌─────────────────────────────┐
   │   STEP 4:                   │
   │  RESPOND                    │
   │  (What to say?)             │
   └─────────────────┬───────────┘
                     │
                     ↓
┌─────────────────────────────────────┐
│  Final Decision                     │
│  - Classification                   │
│  - Priority                         │
│  - Department                       │
│  - Response                         │
└─────────────────────────────────────┘
```

## Detailed Component Breakdown

### 1. **Ticket Input** (No Hardcoding)

```python
# User provides text dynamically
ticket = Ticket(text="I can't log in!")

# Can come from:
# - API endpoint
# - Database query
# - Email
# - Chat interface
# - Any source
```

**Key:** The input is abstract. It's not hardcoded. The agent accepts ANY ticket text.

### 2. **STEP 1: Classification Tool**

**What it does:**
- Takes the ticket text
- Sends it to OpenAI LLM
- Asks: "What type of issue is this?"
- Returns: `LOGIN_BUG`, `BILLING_ISSUE`, etc.

**File:** `src/tools/classifier.py`

**Flow:**
```
Ticket Text: "I can't log in"
   ↓
Prompt to LLM: "Classify this ticket"
   ↓
LLM Response: "LOGIN_BUG"
   ↓
Result: ClassificationResult(ticket_type="LOGIN_BUG")
```

### 3. **STEP 2: Extraction Tool**

**What it does:**
- Takes ticket text + classification from STEP 1
- Sends both to LLM
- Asks: "What details are important?"
- Returns: Priority, sentiment, key issues

**File:** `src/tools/extractor.py`

**Key Insight:** This step USES the result from STEP 1. It's not independent.

**Flow:**
```
Ticket Text + Classification from STEP 1
   ↓
Prompt to LLM: "Extract details. This is a LOGIN_BUG"
   ↓
LLM Response: "Priority: URGENT, Sentiment: ANGRY"
   ↓
Result: ExtractionResult(priority="URGENT", sentiment="ANGRY")
```

### 4. **STEP 3: Router Tool**

**What it does:**
- Takes results from STEP 1 and STEP 2
- Sends to LLM
- Asks: "Which department should handle this?"
- Returns: Department name

**File:** `src/tools/router.py`

**Flow:**
```
Classification + Extraction from STEPS 1 & 2
   ↓
Prompt to LLM: "Route LOGIN_BUG with URGENT priority"
   ↓
LLM Response: "URGENT_SUPPORT"
   ↓
Result: RoutingResult(department="URGENT_SUPPORT")
```

### 5. **STEP 4: Responder Tool**

**What it does:**
- Takes results from ALL previous steps
- Sends to LLM
- Asks: "Draft a response for the customer"
- Returns: Professional response text

**File:** `src/tools/responder.py`

**Flow:**
```
All previous results (Classification, Extraction, Routing)
   ↓
Prompt to LLM: "Draft response. Issue: LOGIN_BUG, Priority: URGENT"
   ↓
LLM Response: "We understand this is urgent..."
   ↓
Result: ResponseResult(response="We understand...")
```

## Data Structures

See `src/models.py` for complete data model definitions.

### Input
```python
Ticket(
    text: str,              # Customer's message
    customer_id: str,       # Who is this from
    timestamp: str          # When was it submitted
)
```

### Output
```python
AgentResult(
    ticket: Ticket,                          # Original input
    classification: ClassificationResult,    # Result from STEP 1
    extraction: ExtractionResult,            # Result from STEP 2
    routing: RoutingResult,                  # Result from STEP 3
    response: ResponseResult,                # Result from STEP 4
    processing_time_seconds: float,          # How long did this take
    success: bool,                           # Did it complete
    error_message: str                       # If it failed, why
)
```

## Integration Points

### Where Data Flows

1. **STEP 1 Output → STEP 2 Input**
   - `ClassificationResult.ticket_type` is passed to extraction

2. **STEP 1 & 2 Outputs → STEP 3 Input**
   - Both results are used for routing decision

3. **STEP 1, 2, & 3 Outputs → STEP 4 Input**
   - All previous results inform the response

### Integration Type: LLM-Based

All decisions are made using **OpenAI's GPT-4o mini** model.

**No other integrations:**
- ❌ Vector databases
- ❌ Rule engines
- ❌ Machine learning models
- ❌ Complex matching algorithms

**Just simple prompting:**
- Ask LLM a question
- Get answer
- Use answer in next question

## Error Handling

Each tool has try/catch blocks:

1. If LLM fails → Return default result
2. If parsing fails → Log error, continue
3. If validation fails → Use fallback value

## Logging & Debugging

Every step is logged:

```
=== STEP 1: CLASSIFY ===
📥 Input to LLM: "Classify this ticket: 'I can't log in'"
📤 LLM Response: "LOGIN_BUG"
✅ Classification: LOGIN_BUG

=== STEP 2: EXTRACT ===
📥 Input to LLM: "Extract priority from: 'I can't log in' (classified as LOGIN_BUG)"
📤 LLM Response: "Priority: URGENT, Sentiment: FRUSTRATED"
✅ Extracted: Priority=URGENT, Sentiment=FRUSTRATED

... and so on
```

Logs are saved to `agent_logs.json` for later analysis.

## For Interviews

When explaining this architecture:

**"This is a sequential agentic workflow where:**

1. **Each step is independent but builds on previous results**
   - Step 1 makes decision A
   - Step 2 uses decision A to make decision B
   - Step 3 uses A & B to make decision C
   - Step 4 uses A, B, & C to make decision D

2. **All decisions are LLM-based for maximum flexibility**
   - Easy to modify behavior by changing prompts
   - No hardcoded rules that are hard to maintain

3. **Full observability through logging**
   - See every decision and why it was made
   - Easy to debug issues

4. **Scalable pattern**
   - Easy to add more steps
   - Easy to add parallel processing
   - Easy to add human-in-the-loop approval

5. **Production-ready from day one**
   - Error handling
   - Logging
   - Structured data
   - Time tracking"

## Common Questions

**Q: Why no vector embeddings?**
A: Not needed for this use case. We're doing classification and routing, not similarity search.

**Q: Why chain LLM calls instead of one big prompt?**
A: Sequential prompts are more explainable and easier to debug. Each step's output is visible and understandable.

**Q: Can this scale?**
A: Yes. Each step is independent and can be parallelized. The orchestrator can be modified to batch process tickets.

**Q: How do I modify behavior?**
A: Change the prompts in each tool. No need to retrain models or change code logic.
