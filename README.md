# WhatsApp Idea Capture Bot — Project #003

Send a **voice note or text on WhatsApp** → the bot transcribes voice (free, via
Groq Whisper), formats it into a proper `IDEA_*.md` file, and commits it straight
into your [dream-project-hub](https://github.com/Sayeed-titan/dream-project-hub)
repo. It replies with the assigned dream number. Idea captured in ~10 seconds,
from anywhere — and it runs **100% on free tiers**.

```
WhatsApp ──► Twilio ──► /webhook ──► (voice? Groq Whisper) ──► GitHub commit ──► "✅ Dream #005"
```

## Free stack
| Piece | Service | Cost |
|-------|---------|------|
| WhatsApp gateway | Twilio WhatsApp Sandbox | Free |
| Voice → text | Groq Whisper (`whisper-large-v3-turbo`) | Free tier |
| Idea storage | GitHub API → your hub repo | Free |
| Hosting | Fly.io / Render / Oracle free tier | Free |

## Quick start (local)
```bash
# 1. set up + run (creates venv, installs deps, copies .env on first run)
#    Windows:  .\run.ps1        macOS/Linux:  ./run.sh
# 2. edit .env with your keys (see table below), then run again
# 3. confirm everything is wired up:
python selftest.py            # offline checks
python selftest.py --live     # also verifies GitHub access + next dream number
```
Health check: open http://localhost:8000/ → `{"status":"ok", ...}`

To let WhatsApp reach your local machine, expose it with a free tunnel:
```bash
cloudflared tunnel --url http://localhost:8000     # or: ngrok http 8000
```
Then point your Twilio sandbox "When a message comes in" webhook at
`https://<your-tunnel>/webhook`.

## Configuration (`.env`)
| Variable | What it is | Where to get it |
|----------|------------|-----------------|
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` | Twilio creds | [console.twilio.com](https://console.twilio.com) |
| `GROQ_API_KEY` | Free Whisper key | [console.groq.com/keys](https://console.groq.com/keys) |
| `GITHUB_TOKEN` | Token with `repo` scope on the hub | [github.com/settings/tokens](https://github.com/settings/tokens) |
| `GITHUB_REPO_OWNER` / `GITHUB_REPO_NAME` | Where ideas are saved | `Sayeed-titan` / `dream-project-hub` |
| `PHONE_WHITELIST` | Numbers allowed to use the bot (blank = open) | your WhatsApp number |
| `DEFAULT_CATEGORY` | Tag when none detected | `PRODUCT` / `TOOL` / `CONTENT` / `CREATIVE` |

See [`.env.example`](.env.example) for the full list with defaults.

## Usage tips
- **Text:** just type the idea. → saved as a new dream.
- **Voice:** send a voice note. → transcribed, then saved.
- **Tag it:** start with a tag to categorise, e.g. `tool: a bot that books meetings`.
  Recognised tags: `product`, `tool`, `content`, `creative`.

## Deploy it always-on (free)
See **[DEPLOY.md](DEPLOY.md)** — step-by-step for Fly.io (best always-on),
Render (easiest), or Oracle Cloud (most powerful), all on free tiers.

## Project layout
```
main.py            FastAPI app + /webhook orchestration
bot/
  config.py        env-driven settings
  transcribe.py    Groq/OpenAI Whisper transcription
  github_store.py  next dream number + commit the idea file
  idea_format.py   slug, title, category, markdown
  twilio_io.py     media download + TwiML reply
selftest.py        run any time to verify the setup
Dockerfile / fly.toml / render.yaml / Procfile   deploy configs
```

## Milestones
- [x] Repo + webhook scaffold
- [x] Text → `.md` committed to the hub repo
- [x] Voice → Groq Whisper → `.md` in the hub repo
- [x] Bot reply with the assigned dream number
- [x] Free-tier, always-on deploy configs (Fly / Render / Oracle)
- [ ] Deployed live and connected to Twilio (needs your accounts/keys — see DEPLOY.md)

## Planning
Full plan & progress log:
[dream-project-hub › #003](https://github.com/Sayeed-titan/dream-project-hub/blob/master/PROJECTS/003_whatsapp-idea-capture-bot/PROJECT.md)
