"""
WhatsApp Idea Capture Bot — Project #003
Receives Twilio WhatsApp webhooks, captures ideas → GitHub .md files.
"""

from fastapi import FastAPI, Form, Request
from fastapi.responses import PlainTextResponse
import uvicorn

app = FastAPI(title="WhatsApp Idea Capture Bot")


@app.get("/")
def health():
    return {"status": "ok", "bot": "WhatsApp Idea Capture Bot #003"}


@app.post("/webhook", response_class=PlainTextResponse)
async def webhook(
    request: Request,
    From: str = Form(...),
    Body: str = Form(default=""),
    MediaUrl0: str = Form(default=None),
    MediaContentType0: str = Form(default=None),
    NumMedia: str = Form(default="0"),
):
    """
    Twilio WhatsApp webhook endpoint.
    Milestone 1: receive + log message (text or voice).
    """
    print(f"[INCOMING] From: {From}")
    print(f"[INCOMING] Body: {Body}")
    print(f"[INCOMING] NumMedia: {NumMedia}")
    if MediaUrl0:
        print(f"[INCOMING] Media: {MediaUrl0} ({MediaContentType0})")

    # Placeholder response — full logic in later milestones
    reply = "Got your idea! Processing... (bot under construction)"

    # Twilio expects TwiML or plain text — plain text works for now
    return reply


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
