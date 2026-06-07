"""Helpers for talking to Twilio: download voice media, build TwiML replies."""
from xml.sax.saxutils import escape

import httpx

from . import config

# Audio content-type -> file extension that Whisper understands.
_EXT_BY_TYPE = (
    ("ogg", "ogg"),
    ("mpeg", "mp3"),
    ("mp3", "mp3"),
    ("mp4", "mp4"),
    ("m4a", "m4a"),
    ("wav", "wav"),
    ("webm", "webm"),
    ("flac", "flac"),
)


def ext_for(content_type: str) -> str:
    ct = (content_type or "").lower()
    for needle, ext in _EXT_BY_TYPE:
        if needle in ct:
            return ext
    return "ogg"  # WhatsApp voice notes are usually audio/ogg (opus)


def download_twilio_media(url: str):
    """Download a Twilio media URL (needs Twilio Basic auth). Returns (bytes, content_type)."""
    auth = (config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        resp = client.get(url, auth=auth)
        resp.raise_for_status()
        return resp.content, resp.headers.get("content-type", "application/octet-stream")


def twiml_reply(message: str) -> str:
    """Wrap a plain message in TwiML so Twilio replies to the user on WhatsApp."""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f"<Response><Message>{escape(message)}</Message></Response>"
    )
