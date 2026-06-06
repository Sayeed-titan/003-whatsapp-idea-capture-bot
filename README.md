# WhatsApp Idea Capture Bot — Project #003

Send a voice note or text on WhatsApp → idea auto-captured as `.md` file in [dream-project-hub](https://github.com/sayeedR63/dream-project-hub).

## Stack
- Python + FastAPI
- Twilio WhatsApp API
- OpenAI Whisper (voice transcription)
- GitHub REST API

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# fill in .env values
python main.py
```

## Milestones
- [x] Repo created, webhook scaffold
- [ ] Twilio sandbox connected
- [ ] Text → .md in GitHub
- [ ] Voice → Whisper → .md in GitHub
- [ ] Bot reply with dream number
- [ ] Deploy to Railway/Render

## Planning
Full plan: [DreamProj #003](https://github.com/sayeedR63/dream-project-hub/blob/main/PROJECTS/003_whatsapp-idea-capture-bot/PROJECT.md)
