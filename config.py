import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = "gpt-4o-mini"  # or "gpt-4" or "gpt-3.5-turbo" (cheaper for testing)

# Agent Configuration
MAX_ITERATIONS = 5
MAX_TOOL_RESPONSE_LENGTH = 3000

# Validate
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in .env file")

print("✅ Configuration loaded successfully")