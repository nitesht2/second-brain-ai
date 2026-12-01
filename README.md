# Second Brain AI

An automated pipeline that turns saved articles, videos, PDFs and X bookmarks into a linked Obsidian wiki, written and maintained by an LLM agent.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Obsidian graph view of a vault built by this pipeline](docs/screenshots/graph-view.png)

## Why it exists

Saving things is easy. Connecting them is the part that never happens, so bookmarks pile up and nothing links to what you read last month. This project follows Andrej Karpathy's [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern: you drop sources into a `raw/` folder, and an agent reads each one, writes or updates source, entity and concept pages, cross-links them with `[[wikilinks]]`, and logs what it changed. You read the result in Obsidian.

The repo holds the code for two setups:

- **Always-on (VPS).** A Linux server watches `raw/` and ingests each new file within seconds using headless Claude Code. This is the production path.
- **Local (Mac).** `auto_ingest.py` ingests `raw/` in one batch through the OpenRouter or DeepSeek API, on a launchd schedule or by hand.

## Features

- **Event-driven ingest.** An inotify watcher hands each new file in `raw/` to `sb_ingest.sh`, which runs one ingest at a time under a lock with a 15 minute timeout. Success requires a clean exit and the file leaving `raw/`. Files that fail 3 times move to `raw/failed/`. A cron sweep every 15 minutes retries anything left behind.
- **Several capture paths, one drop zone.** Obsidian Web Clipper on a Mac (pushed to the VPS with `fswatch` + `scp`), a browser bookmarklet backed by a small local server, video clippers (YouTube captions first, then `yt-dlp` audio and Whisper transcription), X bookmarks via the official API (`xurl`), and document conversion (PDF, Word, PowerPoint, Excel, article URLs) with `markitdown` and `trafilatura`.
- **Book ingest as map-reduce.** `sb_book_ingest.py` reads a book in large chunks for notes, then writes one synthesis page instead of dozens of fragment pages.
- **Synthesis and index.** `auto_ingest.py --synthesize` clusters wiki pages and writes cross-topic pages to `wiki/synthesis/`. The index is regenerated after each run.
- **Local semantic search.** `semantic_index.py` embeds every wiki page with `fastembed` (BAAI bge-small, CPU, no API key) and `brain_query.py` searches it from the terminal.
- **Monitoring that checks output, not liveness.** `sb_outcome_check.sh` verifies that ingest, harvest and backup actually produced something today and alerts on Discord when they did not.
- **Guardrails.** The ingest agent runs with an explicit tool allowlist, `auto_ingest.py` refuses to write files outside the vault, `doc2md.py` and `harvest_x.py` block fetches to private IP ranges, and optional systemd hardening drop-ins confine the agent to the vault.

## How it works (VPS pipeline)

```mermaid
flowchart LR
    clipper["Web Clipper on Mac"] -->|fswatch + scp| raw
    video["Video URL"] -->|clip.py: captions or yt-dlp + Whisper| raw
    xbm["X bookmarks"] -->|harvest_x.py via xurl, twice daily| raw
    docs["PDF / Office / article URL"] -->|doc2md.py| raw
    raw["raw/"] -->|inotify: sb_watcher.sh| ingest["sb_ingest.sh: lock + timeout + claude -p"]
    ingest -->|ok| wiki["wiki/: sources, entities, concepts, index.md, log.md"]
    ingest -->|3 failures| failed["raw/failed/"]
    wiki --> sem["semantic_index.py, nightly"]
    wiki --> skills["scheduled jobs: morning brief, weekly synthesis, decision prep, outcome check"]
    skills --> discord["Discord"]
```

Processed sources move to `raw/processed/` as an audit trail. Long documents are split into chunks under `_staging/` and `book_drip.sh` feeds them into `raw/` one at a time when ingest is idle.

## Tech stack

| Area | Tools |
|------|-------|
| Language | Python 3, Bash |
| Ingest agent | Claude Code CLI in headless mode (`claude -p`) on the VPS; OpenRouter or DeepSeek chat API in `auto_ingest.py` |
| Scheduled skills, Discord delivery | [Hermes Agent](https://github.com/NousResearch/hermes-agent) |
| Scheduling | systemd services and timers, cron (VPS); launchd (Mac) |
| File watching | `inotifywait` (VPS), `fswatch` (Mac) |
| Capture | `yt-dlp`, `youtube-transcript-api`, `faster-whisper` / `whisper.cpp`, `xurl`, `markitdown`, `trafilatura`, `pypdf`, Playwright |
| Search | `fastembed` + NumPy |
| Viewer | Obsidian (plain Markdown with YAML frontmatter) |

## Setup

### Local, on a Mac or Linux laptop

Tested with Python 3.14 on macOS.

```bash
git clone https://github.com/nitesht2/second-brain-ai.git
cd second-brain-ai
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Try it against a throwaway vault first. `SECOND_BRAIN_PATH` defaults to `~/SecondBrain`.

```bash
cp -R vault-template /tmp/test-vault
export SECOND_BRAIN_PATH=/tmp/test-vault

# Preview: no files written or moved. With files in raw/ this still calls the LLM.
.venv/bin/python auto_ingest.py --dry-run

# Real ingest and synthesis. Needs OPENROUTER_API_KEY, or
# SECOND_BRAIN_PROVIDER=deepseek plus DEEPSEEK_API_KEY.
.venv/bin/python auto_ingest.py
.venv/bin/python auto_ingest.py --synthesize

# Weekly review brief written to outputs/ (no API key needed).
.venv/bin/python scripts/weekly_review.py
```

`auto_ingest.py` also reads `KEY=value` lines from `~/.secondbrain.env`, so launchd runs get the same keys. See [`.env.example`](.env.example) for every variable.

Bookmarklet capture: run `.venv/bin/python brain_server.py`, open `http://127.0.0.1:7331/setup`, and drag the button to your bookmarks bar. Clicking it saves the current page URL as a `.txt` file in `~/SecondBrain/raw/`.

`setup.sh` scaffolds `~/SecondBrain` and loads the launchd jobs in [`launchd/`](launchd/) into your user session. The plists hardcode `/Users/YOUR_USER/...` paths (including the repo location) that `setup.sh` does not rewrite, so edit them before running it.

Claude Code users can also drive the vault interactively with the slash commands in [`claude-commands/`](claude-commands/) (`/second-brain-ingest`, `/second-brain-query`, `/second-brain-lint`, `/second-brain-synthesis`).

### Always-on, on a Linux VPS

Needs Ubuntu 22.04 or newer, a logged-in Claude Code CLI, `inotify-tools` and `ffmpeg`. Discord delivery and scheduled skills also need Hermes Agent and a Discord bot token. X harvesting needs an X API app authorized with `xurl`.

```bash
pip install -r requirements.txt -r requirements-vps.txt
sudo apt install -y inotify-tools ffmpeg
```

Then follow [`deploy/vps/README.md`](deploy/vps/README.md), which maps each script and unit file to its install path. Apply the confinement drop-ins in [`deploy/vps/hardened/`](deploy/vps/hardened/README.md) before relying on it: the units run as root by default and the agent reads untrusted web content.

## Configuration

All variables are optional unless the feature that uses them is enabled. Names only; see [`.env.example`](.env.example) for notes.

| Variable | Used by | Purpose |
|----------|---------|---------|
| `SECOND_BRAIN_PATH` | `auto_ingest.py`, `weekly_review.py`, `voicepost_feeder.py` | Vault root (default `~/SecondBrain`) |
| `SECOND_BRAIN_PROVIDER` | `auto_ingest.py` | `openrouter` (default) or `deepseek` |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | `auto_ingest.py`, `voicepost_feeder.py` | OpenRouter credentials and model |
| `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL` | `auto_ingest.py` | DeepSeek credentials and model |
| `NITESH_VOICE_PATH` | `auto_ingest.py` | Folder of voice/style files added to prompts (default `~/.voice`) |
| `BRAIN_VPS_HOST` | `brain_clip.py`, `mac_push_watcher.sh` | SSH target for pushing files to the VPS |
| `BRAIN_PROXY`, `BRAIN_COOKIES` | `clip.py`, `harvest_x.py` | Residential proxy and cookies file for video downloads |
| `SB_VAULT`, `SB_CLAUDE` | `sb_book_ingest.py`, `brain_query.py` | VPS vault root and Claude Code binary |
| `SB_RAW`, `SB_PYTHON`, `SB_DOC2MD`, `SB_CLIP`, `SB_XURL_LOCK` | `harvest_x.py` | Path overrides |
| `SB_NO_RENDER` | `doc2md.py` | Disable the headless-browser fallback |
| `SB_EMBED_BATCH` | `semantic_index.py` | Embedding batch size (default 32) |
| `VOICEPOST_URL`, `VOICEPOST_TOKEN`, `VOICEPOST_CHANNEL_ID`, `VOICEPOST_REPO`, `FEEDER_ENGINE`, `FEEDER_MODEL` | `voicepost_feeder.py` | Optional feeder that turns a wiki page into social post drafts for human review |

## Project structure

```
second-brain-ai/
├── auto_ingest.py          # Local batch ingest, synthesis and index rebuild (OpenRouter / DeepSeek)
├── brain_server.py         # Local bookmarklet server on 127.0.0.1:7331
├── social_downloader.py    # Older Mac video downloader + transcriber (Playwright)
├── setup.sh                # Mac scaffold: vault folders + launchd jobs
├── requirements.txt        # Base deps (Mac and VPS)
├── requirements-vps.txt    # VPS extras: faster-whisper, markitdown, trafilatura, fastembed
├── scripts/                # Mac-side tools: brain_clip.py, daily_digest.py, weekly_review.py, watchers
├── launchd/                # Example launchd plists for the local setup
├── claude-commands/        # Claude Code slash commands for working with the vault
├── deploy/
│   ├── vps/                # Watcher, ingest, retry, harvest, search, backup scripts + systemd units
│   │   ├── scripts/
│   │   ├── skills/         # Scheduled skill prompts (morning brief, weekly synthesis, ...)
│   │   └── hardened/       # Optional systemd confinement drop-ins
│   └── mac/                # fswatch -> scp bridge from the Mac to the VPS
├── social/                 # voicepost_feeder.py: wiki page -> draft posts for review
├── vault-template/         # Empty vault layout (raw/, wiki/, outputs/)
└── docs/                   # Architecture, knowledge model, security, deployment notes
```

The scripts in `deploy/vps/scripts/` are the current source of truth for the VPS pipeline. Parts of [`docs/`](docs/) describe an earlier version where the Hermes agent with DeepSeek ran ingest through a kanban queue.

## Security notes

- Keys live in environment files on each machine and are never committed. `.gitignore` blocks `.env` files and the vault folders.
- `.githooks/pre-commit` blocks commits that contain strings shaped like API keys. Enable it with `git config core.hooksPath .githooks`.
- `brain_server.py` accepts POSTs from any browser origin, so any page you visit could drop a URL into `raw/`. Run it only when you need it.
- More detail in [`docs/SECURITY.md`](docs/SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).

Built by Nitesh Thapa ([@nitesht2](https://github.com/nitesht2)).
