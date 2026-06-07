"""
Turn a raw idea capture (1-2 sentences from WhatsApp) into a structured brief.

Uses Groq's free chat completions (OpenAI-compatible). Default model is
llama-3.3-70b-versatile — fast, free, good at structured output.

Failure is non-fatal: if enrichment fails or is disabled, the caller renders
the old empty template instead and the capture still succeeds.
"""
import json
import logging

from . import config

log = logging.getLogger(__name__)


class EnrichmentError(Exception):
    """Raised when enrichment is disabled, misconfigured, or returns bad output."""


SYSTEM_PROMPT = """You turn a short idea capture (often 1-2 sentences from a \
voice note or WhatsApp text) into a structured idea brief for a solo software \
builder's project hub. The builder logs many ideas; this brief is the seed they \
re-read later when deciding what to actually build.

Be concrete, not generic. If the input is too thin to support a section, say so \
honestly — e.g. "Unclear from the input — needs clarification: <one specific \
question the builder should answer next time>". Never invent specific numbers, \
companies, or claims that the input doesn't support.

Return ONLY a single JSON object with these exact keys:
{
  "title": "<short noun phrase that names the idea, max 80 chars>",
  "problem": "<2-3 sentences: what frustration, gap, or unmet need does this address?>",
  "audience": "<who would use or buy this — specific role/industry, not 'everyone'>",
  "why_it_works": "<2-3 sentences: market signal, defensibility, why now>",
  "rough_size": "<exactly one of: weekend | small | medium | big>",
  "notes": "<anything else worth capturing — adjacent ideas, refs, risks — or empty string>",
  "next_step": "<single concrete first action if the builder decides to pursue this>"
}

Size guide:
- weekend = 1-3 days
- small   = 1-4 weeks
- medium  = 1-3 months
- big     = 3+ months"""


def is_enabled() -> bool:
    return (config.ENRICH_PROVIDER or "").lower() not in ("none", "off", "")


def enrich(text: str) -> dict:
    """Return enriched fields dict. Raises EnrichmentError on any failure."""
    if not is_enabled():
        raise EnrichmentError("Enrichment disabled (ENRICH_PROVIDER=none)")
    if not config.GROQ_API_KEY:
        raise EnrichmentError("GROQ_API_KEY not set")

    from openai import OpenAI

    client = OpenAI(api_key=config.GROQ_API_KEY, base_url=config.GROQ_BASE_URL)
    try:
        completion = client.chat.completions.create(
            model=config.ENRICH_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Raw idea capture:\n\n{text}"},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
            max_tokens=900,
        )
    except Exception as exc:
        raise EnrichmentError(f"LLM call failed: {exc}") from exc

    raw = (completion.choices[0].message.content or "").strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        log.warning("Enrichment returned non-JSON: %s", raw[:200])
        raise EnrichmentError(f"Bad JSON from model: {exc}") from exc

    if not isinstance(data, dict):
        raise EnrichmentError("Model did not return a JSON object")

    # Normalize: every expected key present, defaulted to empty string.
    expected = ("title", "problem", "audience", "why_it_works", "rough_size", "notes", "next_step")
    return {k: str(data.get(k, "")).strip() for k in expected}
