"""
Configuration — all settings come from environment variables (.env locally,
or the host's env vars in the cloud). Nothing secret is hard-coded.
"""
import os

from dotenv import load_dotenv

# Load a local .env if present. On a cloud host (no .env) this is a harmless no-op.
load_dotenv()


def _bool(value: str) -> bool:
    return str(value).strip().lower() in ("1", "true", "yes", "on")


# --- Twilio (WhatsApp) ------------------------------------------------------
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
# Verify each request really came from Twilio. Great for production, but it can
# break behind proxies/tunnels (signed URL != received URL), so it's OFF by default.
VALIDATE_TWILIO_SIGNATURE = _bool(os.getenv("VALIDATE_TWILIO_SIGNATURE", "false"))

# --- Voice transcription ----------------------------------------------------
# "groq"  -> free, fast, OpenAI-compatible (recommended)
# "openai"-> paid OpenAI Whisper
# "none"  -> voice disabled (text only)
TRANSCRIBE_PROVIDER = os.getenv("TRANSCRIBE_PROVIDER", "groq").strip().lower()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "").strip()
TRANSCRIBE_MODEL = os.getenv("TRANSCRIBE_MODEL", "whisper-large-v3-turbo").strip()

# --- Idea enrichment (LLM that drafts Problem/Audience/Why/Size/Next Step) --
# "groq" -> free Groq chat completions (recommended). "none" -> skip enrichment.
ENRICH_PROVIDER = os.getenv("ENRICH_PROVIDER", "groq").strip().lower()
ENRICH_MODEL = os.getenv("ENRICH_MODEL", "llama-3.3-70b-versatile").strip()

# --- GitHub (where ideas are saved) -----------------------------------------
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_REPO_OWNER = os.getenv("GITHUB_REPO_OWNER", "Sayeed-titan").strip()
GITHUB_REPO_NAME = os.getenv("GITHUB_REPO_NAME", "dream-project-hub").strip()
# Blank => use the repo's default branch (the hub uses "master").
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "").strip()
IDEAS_DIR = os.getenv("IDEAS_DIR", "IDEAS").strip().strip("/")
PROJECTS_DIR = os.getenv("PROJECTS_DIR", "PROJECTS").strip().strip("/")

# --- Bot behaviour ----------------------------------------------------------
# Comma-separated phone numbers allowed to use the bot. Blank => allow anyone
# who can reach the webhook (Twilio's sandbox already limits this).
PHONE_WHITELIST = [p.strip() for p in os.getenv("PHONE_WHITELIST", "").split(",") if p.strip()]
# Default tag when none is detected in the message. One of PRODUCT/TOOL/CONTENT/CREATIVE.
_DEFAULT_CATEGORY = os.getenv("DEFAULT_CATEGORY", "PRODUCT").strip().strip("[]").upper() or "PRODUCT"
DEFAULT_CATEGORY = f"[{_DEFAULT_CATEGORY}]"


def repo_full_name() -> str:
    return f"{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}"
