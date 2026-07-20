# Agentic AI Solution: Customer Support Ticket Classifier & Router

A simple, production-ready AI agent that automatically classifies, prioritizes, and routes customer support tickets.

## What This Does

Input: A customer support ticket
```
"I can't log into my account and I have a meeting in 1 hour!"
```

Output: Classified, prioritized, and routed to the right team
```json
{
  "classification": "LOGIN_BUG",
  "priority": "URGENT",
  "department": "TECH_SUPPORT",
  "response": "We understand this is urgent. Our tech team is investigating now..."
}
```

## Quick Start (3 Steps)

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up Your API Key
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# Open .env and replace YOUR_API_KEY_HERE with your actual key from:
# https://platform.openai.com/account/api-keys
```

### Step 3: Run the Agent
```bash
python src/main.py
```

That's it! You'll see the agent process sample tickets and show you:
- How it classifies each ticket
- What priority it assigns
- Which department it routes to
- The response it drafts

## How It Works (High Level)

The agent processes a ticket through 4 steps:

1. **CLASSIFY** → What type of issue? (bug, billing, feature request, etc.)
2. **EXTRACT** → Pull out important info (priority, customer sentiment, etc.)
3. **ROUTE** → Which team should handle this?
4. **RESPOND** → Draft a helpful response

## Project Structure

```
agentic-ai-solution/
├── README.md                    # This file
├── requirements.txt             # Python packages to install
├── .env.example                 # Template for API key (copy to .env)
├── ARCHITECTURE.md              # Detailed system design
│
├── src/                         # Main source code
│   ├── __init__.py
│   ├── main.py                  # ← START HERE - Entry point
│   ├── agent.py                 # Brain of the agent - orchestrates steps
│   ├── config.py                # Configuration (API keys, models, etc.)
│   ├── logger.py                # Logging setup for debugging
│   ├── models.py                # Data structures (Ticket, Result, etc.)
│   └── tools/                   # Individual tools the agent uses
│       ├── __init__.py
│       ├── classifier.py        # Tool: Classify ticket type
│       ├── extractor.py         # Tool: Extract important info
│       ├── router.py            # Tool: Route to department
│       └── responder.py         # Tool: Generate responses
│
├── tests/                       # Unit tests
│   └── __init__.py
│
└── debug/                       # Debugging utilities
    └── debug_example.py         # Example of how to debug
```

## For Interviews

When explaining this to interviewers:

**"This is a multi-step agentic AI workflow."**
- Each step uses the output from the previous step
- The agent reasons through a problem systematically
- All decisions are logged so we can debug
- It follows a state machine pattern

**Key Benefits:**
- ✅ Explainable - You see exactly what the AI decided and why
- ✅ Debuggable - Full audit trail of every LLM call
- ✅ Scalable - Easy to add more steps or tools
- ✅ Production-ready - Error handling and logging built in
- ✅ Flexible - Works with any input (not hardcoded)

## Next Steps to Learn

1. Read through `src/main.py` - shows how to use the agent
2. Look at `src/agent.py` - see how steps are orchestrated
3. Check `src/tools/` - individual tool implementations
4. Run it and see the output!

## Common Questions

**Q: How much will this cost?**
A: Almost nothing. You get \$5 free credits from OpenAI. Our agent uses GPT-4o mini which is very cheap (~\$0.0001 per ticket).

**Q: Can I modify the agent?**
A: Yes! Everything is commented and modular. Change prompts, add steps, modify routing logic easily.

**Q: How do I handle errors?**
A: Check the logs. Every LLM call is logged. If something fails, you'll see exactly what happened.

**Q: Can I use a different LLM?**
A: Yes, but requires code changes in `config.py`. For now, this uses OpenAI.

---

**Ready to learn? Start with:** `python src/main.py`
