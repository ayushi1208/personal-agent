# personal-agent

Testing capabilities of a personal agent for day to day tasks.

---

## AI News Digest Agent

A daily agent that searches curated AI/ML RSS feeds, summarizes the top stories using Groq (Llama 3.3), and emails you a clean HTML digest with highlights and links.

### How it works

```
RSS Feeds (Google News, ArXiv, Hugging Face, MIT Tech Review, The Verge, VentureBeat)
    ↓
feedparser — filters last 24 hours, deduplicates
    ↓
Groq (llama-3.3-70b-versatile) — generates highlights + overview
    ↓
Resend — sends HTML email digest
    ↓
schedule — runs automatically every day at your chosen time
```

### Prerequisites

- Python 3.9+
- A free [Groq API key](https://console.groq.com) (generous free tier)
- A free [Resend API key](https://resend.com) (3,000 emails/month, 100/day)

### Setup

**1. Clone and install dependencies**

```bash
git clone <repo-url>
cd personal-agent
pip install -r requirements.txt
```

**2. Configure your environment**

```bash
cp .env.example .env
```

Edit `.env` and fill in:

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Your free Groq API key from [console.groq.com](https://console.groq.com) |
| `RESEND_API_KEY` | Your free Resend API key from [resend.com](https://resend.com) |
| `EMAIL_SENDER` | Verified sender address in Resend (use `onboarding@resend.dev` for quick testing) |
| `EMAIL_RECIPIENT` | Where to send the digest |
| `SCHEDULE_TIME` | Daily send time in 24h format, e.g. `08:00` (default: `08:00`) |
| `RUN_ON_STARTUP` | Set to `true` to also run when the agent first starts |

> **Note on sender address:** For testing, `onboarding@resend.dev` works out of the box but can only deliver to the email you signed up with. For production, verify your own domain in Resend and use an address from that domain.

### Usage

**Send a digest right now (one-shot):**

```bash
python main.py --now
```

**Run as a daily scheduled agent:**

```bash
python main.py
```

The agent will run in the foreground and send a digest every day at your configured `SCHEDULE_TIME`. Keep the terminal open (or run it as a background process / cron job).

**Run with a startup digest + daily schedule:**

```bash
RUN_ON_STARTUP=true python main.py
```

### Project structure

```
personal-agent/
├── src/
│   ├── searcher.py     # Fetches & deduplicates articles from RSS feeds
│   ├── summarizer.py   # Summarizes articles using Groq (Llama 3.3)
│   ├── emailer.py      # Builds and sends the HTML email via Resend
│   └── workflow.py     # Orchestrates the full pipeline
├── main.py             # Entry point with CLI flags and scheduler
├── requirements.txt
├── .env.example        # Configuration template
└── README.md
```

### RSS sources

| Source | Coverage |
|---|---|
| Google News (AI Model Release) | New model launches & benchmarks |
| Google News (ML Breakthrough) | Research breakthroughs & innovations |
| ArXiv cs.AI | AI research papers |
| ArXiv cs.LG | Machine learning papers |
| ArXiv cs.CL | NLP & language model papers |
| Hugging Face Blog | Model releases & tutorials |
| DeepMind Blog | DeepMind research & announcements |
| MIT Technology Review | AI industry & policy |
| TechCrunch - AI | Tech-focused AI news |
| VentureBeat - AI | AI business & startups |
