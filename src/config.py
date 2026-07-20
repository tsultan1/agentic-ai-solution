# Configuration Module
# ====================
# This file handles all configuration settings for the agent.
# It loads API keys from environment variables and defines constants.

import os
from dotenv import load_dotenv

# Load environment variables from .env file
# This reads the .env file and makes those values available via os.environ
load_dotenv()

# ============================================
# OpenAI API Configuration
# ============================================

# Get API key from environment (set in .env file)
# If not found, raise error (won't work without it)
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    raise ValueError(
        "❌ ERROR: OPENAI_API_KEY not found!\n"
        "Please create a .env file with your OpenAI API key.\n"
        "See .env.example for template."
    )

# Which model to use for LLM calls
# gpt-4o-mini = fast + cheap (perfect for this project)
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

# OpenAI API endpoint
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')

# ============================================
# Agent Configuration
# ============================================

# Temperature controls randomness in LLM responses
# 0.0 = deterministic (same input = same output)
# 1.0 = very random (more creative)
# We use 0.3 because we want consistent classifications
AGENT_TEMPERATURE = 0.3

# Maximum tokens (words) in LLM response
# Limits how long responses can be
AGENT_MAX_TOKENS = 500

# ============================================
# Department Routing Configuration
# ============================================

# Valid departments that tickets can be routed to
# Used by the router tool to validate routing decisions
VALID_DEPARTMENTS = [
    'TECH_SUPPORT',      # For technical/bug issues
    'BILLING_SUPPORT',   # For payment/subscription issues
    'FEATURE_REQUEST',   # For feature requests
    'GENERAL_SUPPORT',   # For general questions
    'URGENT_SUPPORT',    # For critical/urgent issues
]

# ============================================
# Priority Levels
# ============================================

# Valid priority levels for tickets
VALID_PRIORITIES = [
    'LOW',               # Can wait, no urgency
    'MEDIUM',            # Normal priority
    'HIGH',              # Needs attention soon
    'URGENT',            # Critical, needs immediate attention
]

# ============================================
# Logging Configuration
# ============================================

# Enable detailed logging
# When True, you'll see every LLM call and response
DEBUG_MODE = os.getenv('DEBUG_MODE', 'True').lower() == 'true'

# Log file path (where to save logs)
LOG_FILE = 'agent_logs.json'

print("✅ Configuration loaded successfully")
print(f"   Model: {OPENAI_MODEL}")
print(f"   Debug Mode: {DEBUG_MODE}")
