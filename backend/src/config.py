"""All env-driven settings in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY", "")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "TravelAgent_BagWati")

PERCEPTION_MODEL = os.getenv("PERCEPTION_MODEL", "qwen/qwen3.8-27b")
REASONING_MODEL = os.getenv("REASONING_MODEL", "openai/gpt-oss-20b")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "gemini-3-flash-preview")

MCP_URL = os.getenv("MCP_URL", "")  # empty -> spawn the server over stdio
MCP_HOST, MCP_PORT = "127.0.0.1", 8002

CHECKPOINT_DB = str(DATA_DIR / "bagwati_memory.sqlite")
PG_CONN = os.getenv("PG_CONN", "")  # empty -> no long-term memory store
