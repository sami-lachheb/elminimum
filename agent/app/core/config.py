"""Configuration module for OpenRouter API and application settings."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenRouter API Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_ENDPOINT = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = "qwen/qwen3-coder-next"  # qwen3-coder model via OpenRouter

# CTFd API Configuration
CTFD_BASE_URL = os.getenv("CTFD_BASE_URL", "http://ctfd:8000")
CTFD_API_TOKEN = os.getenv("CTFD_API_TOKEN")

# Application Configuration
GENERATION_TIMEOUT = 30  # seconds
PARSER_MAX_TOKENS = 1000
GENERATOR_MAX_TOKENS = 2000

# CORS Configuration
CORS_ORIGINS = [
    "http://localhost:8501",
    "http://localhost",
    "http://127.0.0.1:8501",
]

# Output Configuration
OUTPUT_DIRECTORY = Path(os.getenv("OUTPUT_DIRECTORY", "/challenges/generated"))
AGENT_CHECKPOINT_DB_PATH = os.getenv("AGENT_CHECKPOINT_DB_PATH", "/app/data/agent_checkpoints.db")

# LangSmith / Observability Configuration
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "gcslp-agent")
LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")

if LANGSMITH_TRACING and LANGSMITH_API_KEY:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = LANGSMITH_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = LANGSMITH_PROJECT
    os.environ["LANGCHAIN_ENDPOINT"] = LANGSMITH_ENDPOINT

# Validate output directory is writable
try:
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    test_file = OUTPUT_DIRECTORY / ".write_test"
    test_file.touch()
    test_file.unlink()
except PermissionError as e:
    raise RuntimeError(f"Output directory {OUTPUT_DIRECTORY} is not writable: {e}")
except OSError as e:
    raise RuntimeError(f"Output directory {OUTPUT_DIRECTORY} is not writable: {e}")

# Validate API key is set
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY environment variable is not set")

# Validate CTFd API token is set
if not CTFD_API_TOKEN:
    raise ValueError("CTFD_API_TOKEN environment variable is not set")
