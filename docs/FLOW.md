# WhatsApp Idea Capture Bot — Process Flow

> Step-by-step diagram of what happens between you tapping send on WhatsApp and
> a fully-enriched Dream #NNN appearing in your hub repo + dashboard.

---

## End-to-end pipeline (n8n-style flow)

```mermaid
flowchart TD
    %% ===== Step 0: capture =====
    A([Step 0<br/>You speak or type an idea<br/>on WhatsApp]):::user
    A -->|"WhatsApp message<br/>(text or voice note)"| B[/Twilio WhatsApp<br/>Sandbox/]:::twilio

    %% ===== Step 1: webhook =====
    B -->|"POST /webhook<br/>(form-encoded)"| C[Render-hosted FastAPI<br/>whatsapp-idea-capture-bot]:::render

    %% ===== Step 2: gating =====
    C --> D{Twilio signature<br/>valid?<br/><i>(if enabled)</i>}:::check
    D -- no --> X1([Reply: 403 signature failed]):::stop
    D -- yes --> E{Sender on<br/>PHONE_WHITELIST?}:::check
    E -- no  --> X2([Reply: not on list]):::stop
    E -- yes --> F{Voice note?<br/>NumMedia &gt; 0 and<br/>audio content-type}:::check

    %% ===== Step 3: voice path =====
    F -- yes --> G[Download media from Twilio<br/>Basic auth: SID + token]:::render
    G --> H[Groq Whisper API<br/>whisper-large-v3-turbo<br/><b>FREE</b>]:::groq
    H -->|"transcribed text"| I[Merge transcript<br/>+ any caption text]:::render
    F -- no --> I

    %% ===== Step 4: parse & enrich =====
    I --> J[Detect category tag<br/>PRODUCT / TOOL / CONTENT / CREATIVE]:::render
    J --> K[Groq Chat Completions<br/>llama-3.3-70b-versatile<br/><b>FREE</b><br/>draft Problem / Audience /<br/>Why / Size / Next step]:::groq
    K -->|"JSON brief"| L[Build title + slug<br/>+ filename<br/>IDEA_YYYY-MM-DD_NNN_slug.md]:::render

    %% ===== Step 5: GitHub write =====
    L --> M[GitHub API<br/>scan IDEAS/ + PROJECTS/<br/>compute next dream NNN]:::github
    M --> N[GitHub API<br/>PUT IDEAS/IDEA_*.md<br/>commit signed by token]:::github
    N --> O[GitHub API<br/>PATCH DASHBOARD.md<br/>add row to backlog table]:::github
    O --> P[GitHub API<br/>PATCH DREAMER.md<br/>add row to registry table]:::github

    %% ===== Step 6: reply =====
    P --> Q[Build TwiML reply<br/>✅ Captured Dream #NNN]:::render
    Q -->|"200 + TwiML XML"| B
    B -->|"WhatsApp reply"| A

    %% ===== legend =====
    classDef user    fill:#e0f7fa,stroke:#006064,color:#004d40
    classDef twilio  fill:#fde0e0,stroke:#b71c1c,color:#7f0000
    classDef render  fill:#e8f5e9,stroke:#1b5e20,color:#1b5e20
    classDef groq    fill:#fff3e0,stroke:#e65100,color:#bf360c
    classDef github  fill:#ede7f6,stroke:#311b92,color:#311b92
    classDef check   fill:#fffde7,stroke:#f57f17,color:#5d4037
    classDef stop    fill:#ffcdd2,stroke:#b71c1c,color:#7f0000
```

---

## What touches what (services + cost)

| Step | Service | Free? | Used for |
|------|---------|-------|----------|
| 0    | Your phone (WhatsApp) | yes | Voice/text input |
| 1    | Twilio WhatsApp Sandbox | yes (dev sandbox) | Webhook delivery + reply |
| 2    | Render web service (Singapore region) | yes (free tier — sleeps after ~15 min idle) | FastAPI host |
| 3    | Groq Whisper (`whisper-large-v3-turbo`) | yes | Voice → text |
| 4    | Groq Chat (`llama-3.3-70b-versatile`) | yes | Raw idea → structured brief |
| 5    | GitHub API (fine-grained PAT, Contents R/W on hub repo) | yes | Commit `IDEAS/*.md`, patch `DASHBOARD.md` + `DREAMER.md` |
| 6    | Twilio → WhatsApp | yes (within sandbox) | Confirmation reply |

**Total monthly cost: $0.** No payment method on any account.

---

## What gets created on a successful capture

After one WhatsApp message, **three commits** land on the hub's default branch:

1. `Capture Dream #NNN — <title> (via WhatsApp bot)` → creates `IDEAS/IDEA_YYYY-MM-DD_NNN_slug.md`
2. `DASHBOARD: add Dream #NNN — <title>` → adds a row to the **Dream Idea Backlog** table
3. `DREAMER: register Dream #NNN — <title>` → adds a row to the **Project Registry** table

The idea file itself contains the LLM-drafted brief — not just the raw message, not a `<!-- TODO -->` skeleton. You re-read the brief later and either ship it, archive it, or promote it to a real project.

---

## Failure modes (what happens when something breaks)

| If this fails | What the user sees | Why we can survive it |
|---------------|--------------------|----------------------|
| Twilio signature check | "Signature check failed." | Off by default; turn on only behind a stable URL |
| Groq Whisper down | "Couldn't transcribe that voice note" | Send the idea as text instead |
| Groq LLM down / quota | Capture still succeeds, file has `<!-- TODO -->` placeholders | Enrichment is non-fatal |
| GitHub API down | "Couldn't save the idea — GitHub error" | User retries; nothing lost |
| DASHBOARD/DREAMER patch fails | Capture still succeeds; indexes just miss this row | Idea file is the source of truth |
| Render cold start (~30s) | First message after idle takes ~30s | UptimeRobot ping every 10 min keeps it warm |
