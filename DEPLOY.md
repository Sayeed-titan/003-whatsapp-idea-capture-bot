# Deploy the bot — always-on, for free

Goal: capture ideas **any time** (even when your PC is off) without paying.
You'll get three free keys, deploy to a free host, then point Twilio at it.

---

## Step 1 — Get your three keys (all free)

1. **Groq (free Whisper)** → https://console.groq.com/keys → *Create API Key* → copy `gsk_...`
2. **GitHub token** → https://github.com/settings/tokens
   - Classic: scope **`repo`** (the hub is private, so this is required).
   - Fine-grained: repo access to `dream-project-hub`, **Contents: Read and write**.
3. **Twilio** → https://console.twilio.com → copy **Account SID** + **Auth Token**.
   - Activate the WhatsApp sandbox: *Messaging → Try it out → Send a WhatsApp message*,
     then send the `join <code>` message it shows you from your phone.

Keep these handy — you'll paste them into your host's environment variables (never into git).

---

## Step 2 — Pick a host

| Host | Always-on? | Setup | Notes |
|------|-----------|-------|-------|
| **Fly.io** ⭐ | ✅ Yes (24/7) | Medium | Best for "never miss an idea". Free shared VM stays awake. |
| **Render** | ⚠️ Sleeps ~15 min idle | Easiest | First message after sleep wakes it (~30–50s cold start), then fast. |
| **Oracle Cloud** | ✅ Yes (real VM) | Most | Most powerful free tier; needs Linux/SSH comfort. |

### Option A — Fly.io (recommended: always-on)
```bash
# install flyctl: https://fly.io/docs/flyctl/install/
fly auth login
fly launch --copy-config --no-deploy        # uses the included fly.toml; pick a unique app name
fly secrets set \
  GROQ_API_KEY=gsk_xxx \
  GITHUB_TOKEN=ghp_xxx \
  TWILIO_ACCOUNT_SID=ACxxx \
  TWILIO_AUTH_TOKEN=xxx \
  PHONE_WHITELIST=+8801XXXXXXXXX
fly deploy
fly open        # your public URL, e.g. https://003-whatsapp-idea-capture-bot.fly.dev
```
`fly.toml` already sets `min_machines_running = 1` and `auto_stop_machines = false`,
so it stays awake 24/7 within the free allowance.

### Option B — Render (recommended: easiest)
1. Push this repo to GitHub (already done for #003).
2. https://render.com → **New + → Blueprint** → connect the repo. It reads `render.yaml`.
3. When prompted, fill the secret env vars (`GROQ_API_KEY`, `GITHUB_TOKEN`,
   `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `PHONE_WHITELIST`).
4. Deploy → copy your URL, e.g. `https://whatsapp-idea-capture-bot.onrender.com`.

> Free Render services sleep when idle. To soften cold starts you can ping `/`
> every ~10 min with a free uptime monitor (e.g. UptimeRobot). Optional.

### Option C — Oracle Cloud Always Free (most powerful)
Create an **Always Free** VM (Ampere/AMD), install Docker, then:
```bash
git clone https://github.com/Sayeed-titan/003-whatsapp-idea-capture-bot.git
cd 003-whatsapp-idea-capture-bot
docker build -t idea-bot .
docker run -d --restart=always -p 80:8000 --env-file .env idea-bot
```
Open port 80 in the VM's security list. This box is genuinely always-on and free forever.

---

## Step 3 — Point Twilio at your deployed bot
In the Twilio Console → **Messaging → Try it out → WhatsApp sandbox settings**:
- **When a message comes in:** `https://YOUR-DEPLOYED-URL/webhook`  (method: **POST**)
- Save.

---

## Step 4 — Test it
1. From your phone, send a text to the sandbox number: *"product: an app that splits restaurant bills"*.
2. You should get back: **✅ Captured Dream #00X — an app that splits restaurant bills**.
3. Check your hub repo's `IDEAS/` folder — the new file is there.
4. Send a **voice note** describing an idea → it gets transcribed and saved the same way.

---

## Troubleshooting
- **No reply / 500** → check host logs (`fly logs`, Render dashboard, or `docker logs`).
  Most issues are a missing/typo'd env var. Run `python selftest.py --live` locally with
  the same values to confirm GitHub access.
- **"GitHub error (BadCredentials)"** → token lacks `repo` scope, or can't see the private hub.
- **Voice fails** → confirm `GROQ_API_KEY` is set and `TRANSCRIBE_PROVIDER=groq`.
- **Wrong dream number** → numbering = max of existing `IDEAS/` + `PROJECTS/` numbers, +1.
- **Sandbox stopped replying** → Twilio sandbox needs a re-`join` after 72h of inactivity.
- **Hardening:** set `PHONE_WHITELIST` to your number(s), and once on a stable HTTPS URL you
  can set `VALIDATE_TWILIO_SIGNATURE=true` to reject any request not signed by Twilio.
