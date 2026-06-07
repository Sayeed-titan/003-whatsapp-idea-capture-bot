"""
WhatsApp Idea Capture Bot — Project #003
========================================
Send a text or voice note on WhatsApp -> the bot transcribes voice (Groq Whisper,
free), drafts Problem/Audience/Why/Size/Next Step with a free Groq LLM, commits
a structured IDEA_*.md to the private dream-project-hub repo, AND adds a row to
DASHBOARD.md + DREAMER.md so it shows up in the indexes. Replies with the
assigned dream #.

Run locally:   python main.py
Run in cloud:  uvicorn main:app --host 0.0.0.0 --port $PORT
"""
import logging
import os

from fastapi import FastAPI, Form, Request, Response
import uvicorn

from bot import config, enrich, github_store, hub_updater
from bot.enrich import EnrichmentError
from bot.idea_format import (build_filename, build_markdown, detect_category,
                             make_title, today_str)
from bot.transcribe import TranscriptionError, is_enabled, transcribe
from bot.twilio_io import download_twilio_media, ext_for, twiml_reply

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("idea-bot")

app = FastAPI(title="WhatsApp Idea Capture Bot #003")

XML = "application/xml"


def _xml(message: str, status_code: int = 200) -> Response:
    return Response(content=twiml_reply(message), media_type=XML, status_code=status_code)


def _is_allowed(from_number: str) -> bool:
    if not config.PHONE_WHITELIST:
        return True
    number = from_number.replace("whatsapp:", "").strip()
    return number in config.PHONE_WHITELIST


@app.get("/")
def health():
    """Health check + a quick view of how the bot is configured (no secrets)."""
    return {
        "status": "ok",
        "bot": "WhatsApp Idea Capture Bot #003",
        "saves_to": config.repo_full_name(),
        "branch": config.GITHUB_BRANCH or "(repo default)",
        "voice": config.TRANSCRIBE_PROVIDER if is_enabled() else "disabled",
        "enrich": config.ENRICH_PROVIDER if enrich.is_enabled() else "disabled",
        "enrich_model": config.ENRICH_MODEL if enrich.is_enabled() else None,
        "github_token_set": bool(config.GITHUB_TOKEN),
        "whitelist_size": len(config.PHONE_WHITELIST),
    }


@app.post("/webhook")
async def webhook(
    request: Request,
    From: str = Form(...),
    Body: str = Form(default=""),
    NumMedia: str = Form(default="0"),
    MediaUrl0: str = Form(default=None),
    MediaContentType0: str = Form(default=None),
):
    """Twilio WhatsApp webhook: capture an idea (text or voice) -> GitHub .md file."""
    # Optional: verify the request genuinely came from Twilio.
    if config.VALIDATE_TWILIO_SIGNATURE:
        from twilio.request_validator import RequestValidator

        form = await request.form()
        valid = RequestValidator(config.TWILIO_AUTH_TOKEN).validate(
            str(request.url), dict(form), request.headers.get("X-Twilio-Signature", "")
        )
        if not valid:
            log.warning("Rejected request: bad Twilio signature")
            return _xml("Signature check failed.", status_code=403)

    if not _is_allowed(From):
        log.warning("Rejected message from non-whitelisted number: %s", From)
        return _xml("Sorry — this is a private idea bot and your number isn't on the list.")

    try:
        num_media = int(NumMedia or "0")
    except ValueError:
        num_media = 0

    idea_text = (Body or "").strip()
    source = "WhatsApp text"

    # Voice note -> transcribe it.
    if num_media > 0 and MediaUrl0:
        content_type = MediaContentType0 or ""
        if content_type.startswith("audio") or "ogg" in content_type.lower():
            try:
                audio, real_type = download_twilio_media(MediaUrl0)
                transcript = transcribe(audio, filename=f"voice.{ext_for(real_type or content_type)}")
                idea_text = "\n\n".join(t for t in (transcript, idea_text) if t).strip()
                source = "WhatsApp voice note"
            except TranscriptionError as exc:
                log.exception("Transcription unavailable")
                return _xml(f"Couldn't transcribe that voice note: {exc}")
            except Exception:
                log.exception("Voice handling failed")
                return _xml("Couldn't process that voice note. Try again, or send the idea as text.")
        else:
            log.info("Ignoring non-audio media (%s)", content_type)

    if not idea_text:
        return _xml("Send me an idea as text or a voice note and I'll save it to your hub. 💡")

    category, cleaned = detect_category(idea_text, config.DEFAULT_CATEGORY)

    # Draft the structured fields with a free LLM. Non-fatal — empty template
    # is still better than no capture.
    enriched = None
    if enrich.is_enabled():
        try:
            enriched = enrich.enrich(cleaned)
            log.info("Enriched idea via %s", config.ENRICH_MODEL)
        except EnrichmentError as exc:
            log.warning("Enrichment skipped: %s", exc)
        except Exception:
            log.exception("Enrichment crashed — falling back to empty template")

    title = (enriched or {}).get("title") or make_title(cleaned)
    captured_date = today_str()
    enriched_source = (
        f"{source} (auto-captured via bot #003, enriched by {config.ENRICH_MODEL} on Groq)"
        if enriched else f"{source} (auto-captured via bot #003)"
    )

    # Save to GitHub.
    try:
        repo = github_store.get_repo()
        branch = github_store.resolve_branch(repo)
        number = github_store.next_number(repo, branch)
        filename = build_filename(number, title, date=captured_date)
        path = f"{config.IDEAS_DIR}/{filename}"
        markdown = build_markdown(
            number, title, category, cleaned,
            source=enriched_source, date=captured_date, enriched=enriched,
        )
        github_store.create_idea_file(
            repo, branch, path, markdown,
            f"Capture Dream #{number:03d} — {title} (via WhatsApp bot)",
        )
    except Exception as exc:
        log.exception("Failed to save idea to GitHub")
        return _xml(f"Couldn't save the idea — GitHub error ({type(exc).__name__}). Check the bot logs.")

    # Best-effort: add a row to DASHBOARD.md + DREAMER.md.
    try:
        results = hub_updater.add_to_hub_indexes(
            repo, branch,
            number=number, title=title, file_path=path,
            category=category, captured_date=captured_date,
        )
        log.info("Hub index updates: %s", results)
    except Exception:
        log.exception("Hub index update crashed — idea file already saved, ignoring")

    log.info("Captured #%03d: %s", number, title)
    reply = (
        f"✅ Captured Dream #{number:03d} — {title}\n"
        f"Tag: {category}\n"
        f"Saved to {config.GITHUB_REPO_NAME}/{config.IDEAS_DIR}."
    )
    if enriched:
        reply += "\nDraft brief written (Problem / Audience / Size / Next Step). Edit in the file."
    return _xml(reply)


if __name__ == "__main__":
    # Local dev: auto-reload on code changes.
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")), reload=True)
