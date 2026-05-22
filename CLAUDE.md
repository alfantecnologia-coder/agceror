# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: Error Fix & Troubleshooting Portal

A static site for diagnosing and fixing errors across multiple technology stacks. Provides step-by-step solutions, root cause analysis, and prevention tips. Built with Astro, TailwindCSS, and automated content generation via Python scripts.

## Tech Stack

- **Frontend:** Astro (static site generation) + TailwindCSS v4
- **Content:** Markdown files in `content/errors/`
- **Automation:** Python 3.9+ scripts for error guide generation
- **AI Providers:** Groq (default) or Google Gemini
- **Deployment:** Cloudflare Pages
- **Data:** Per-letter CSV error management (`data/errors_*.csv`)

## Project Structure

```
AGC-WEBSITE/
├── content/errors/            ← Generated error .md articles
├── data/errors_*.csv          ← Source of truth (per-letter files)
├── scripts/
│   ├── api_client.py          ← AI provider abstraction (Groq/Gemini)
│   ├── generate.py            ← Main error guide generation CLI
│   ├── quality_gate.py        ← Content validation (word count, reading level, sections)
│   ├── internal_links.py      ← Bidirectional error linking
│   └── markdown_writer.py     ← Safe atomic file writing
├── src/
│   ├── layouts/Layout.astro   ← Main layout (header, footer, nav)
│   └── pages/
│       ├── index.astro        ← Homepage
│       ├── about.astro        ← About page
│       ├── search.astro       ← Search page (Pagefind integration)
│       ├── categories.astro   ← Error category browser
│       └── errors/[slug].astro ← Dynamic error detail pages
├── prompts/article.txt        ← AI prompt template (reusable)
├── astro.config.mjs
├── tailwind.config.mjs
└── package.json
```

## Development Commands

### Content Generation

```bash
# Generate next 20 pending errors (default)
npm run generate:batch

# Generate specific batch sizes (10-50)
npm run generate:batch:10          # Generate 10 error guides
npm run generate:batch:30          # Generate 30 error guides
npm run generate:batch:50          # Generate 50 error guides

# Generate random N errors (10-50)
npm run generate:random:10         # Random 10 errors
npm run generate:random:30         # Random 30 errors
npm run generate:random:50         # Random 50 errors

# Generate only priority 1 errors
npm run generate:priority1         # 20 priority 1 errors
npm run generate:priority1:50      # 50 priority 1 errors

# Regenerate single error
npm run generate:single -- http-404-not-found

# Preview without writing files
npm run generate:dry-run

# Update internal error links
npm run links
```

### Batch Size Configuration

**Range:** 10-50 guides per run  
**Default:** 20 guides  
**Validation:** Enforced in both CLI and GitHub Actions

**CLI Usage:**
```bash
python scripts/generate.py --batch 30          # Generate 30 error guides
python scripts/generate.py --batch 50 --priority 1  # 50 priority 1 errors
python scripts/generate.py --random 25         # Random 25 error guides
```

## Architecture & Key Concepts

### Content Pipeline

1. **Data Layer:** `data/errors_*.csv` is the single source of truth (per-letter files)
   - Errors split by first letter of error code/title (e.g., `404 Not Found` → `errors_4.csv`)
   - Fields: error_code, error_title, slug, category, status (pending/done/failed), priority (1/2), severity

2. **Generation Flow:**
   - Read pending errors from CSV
   - Check if `.md` already exists (dedup protection)
   - Send to AI via `api_client.py` (Groq or Gemini)
   - Validate with `quality_gate.py` (word count, reading level, clichés, 6 sections)
   - Write to `content/errors/[slug].md` via `markdown_writer.py`
   - Update CSV status to `done`
   - Inject bidirectional error links via `internal_links.py`

3. **Quality Gate Checks:**
   - Word count: 500–900 words
   - Reading level: Flesch-Kincaid grade ≤ 11
   - Required sections: 6 (What is This Error, Why Does This Happen, How to Fix It, Quick Workaround, Prevention Tips, Related Errors)
   - No AI clichés (delve, leverage, cutting-edge, etc.)
   - No generic intro patterns
   - Valid frontmatter with error_code, category, severity + description ≤ 160 chars

4. **Logging:**
   - `logs/usage.log` — Token usage per generation
   - `logs/writes.log` — File operations
   - `logs/quality_failures.log` — Failed validations

### Article Structure

Every error troubleshooting guide has:
- **Frontmatter:** title, slug, error_code, description, keywords, category, severity, related_errors, dates, author, schema_type
- **Body:** 6 required sections (see quality gate above)
- **Schema:** HowTo schema for troubleshooting steps + Article JSON-LD for SEO

### API Client (`api_client.py`)

- Abstracts Groq and Gemini behind unified interface
- **Multiple API key rotation** — Automatically rotate between keys on rate limit
- Retry logic: 3 retries with exponential backoff on rate limits
- Token usage logging to `logs/usage.log`
- API rotation logging to `logs/api_rotation.log`
- Daily limit enforcement (default 100 tokens/day, configurable)

**Multiple API Key Configuration:**

Single key (default):
```bash
GROQ_API_KEY=your_key
GEMINI_API_KEY=your_key
```

Multiple keys (comma or pipe separated):
```bash
GROQ_API_KEY=key1,key2,key3
GEMINI_API_KEY=key1|key2|key3
```

When rate limited, automatically rotates to next key in the list.

### Markdown Writer (`markdown_writer.py`)

- Hash-based dedup: skips if content unchanged
- Atomic writes: temp file → rename (prevents corruption)
- Frontmatter validation before writing
- Logs all operations to `logs/writes.log`

### Internal Linker (`internal_links.py`)

- Injects up to 3 inline links per guide (natural placement)
- Bidirectional: if Error A links to Error B, B links to A
- Updates "Related Errors" section with slugs
- Runs after every batch generation

## Configuration

### .env Setup

```bash
AI_PROVIDER=groq              # or gemini
GROQ_API_KEY=your_key
GEMINI_API_KEY=your_key
DAILY_LIMIT=100               # Max tokens/day
BATCH_SIZE=20                 # Default batch size
```

### Astro Config

- Output: static (100% SSG, no runtime)
- Site URL: https://error-fix.example.com (update for production)
- Tailwind integration enabled

## Common Tasks

### Add new errors
1. Edit the appropriate `data/errors_{letter}.csv` file
2. Add rows with status=pending, priority=1/2, severity=critical/warning/info
3. Run `npm run generate:batch`

### Regenerate single error
```bash
npm run generate:single -- http-404-not-found
```

### Preview generation without writing
```bash
npm run generate:dry-run
```

### Update all internal error links
```bash
npm run links
```

### Check generation logs
```bash
cat logs/quality_failures.log    # Failed validations
cat logs/usage.log               # Token usage
cat logs/writes.log              # File operations
```

## Deployment

### Cloudflare Pages

**Build command:**
```bash
npm run build && npx pagefind --site dist
```

**Output directory:** `dist/`

**Environment:** NODE_VERSION=18

## SEO & E-E-A-T

- ✓ Schema markup: HowTo + Article JSON-LD per page
- ✓ Meta tags: title, description, canonical
- ✓ Author byline: "Error Fix Team" on every guide
- ✓ Editorial note: "Verified solutions and tested fixes"
- ✓ Dates visible: datePublished, dateModified
- ✓ About page: clear mission statement
- ✓ Contact: email link on about page
- ✓ Privacy Policy & Terms pages (static, minimal)

## Phase Roadmap

**Phase 1 (Current):** 100–500 error guides
- 8 core categories (API, Database, Network, Auth, Config, Performance, System, Dependency)
- Priority 1 errors first
- Strict quality gate

**Phase 2:** 500–2,000 error guides
- Add error variations and related issues
- OG image generation per error
- Split sitemaps by category

**Phase 3:** 2,000+ error guides
- IndexNow integration for faster indexing
- Multi-language support (hreflang)
- Video troubleshooting guides per error

## gstack

gstack is installed at `~/.claude/skills/gstack` and provides specialized skills for code review, planning, design, deployment, and more.

### Web Browsing

**Use the `/browse` skill from gstack for all web browsing.** Never use `mcp__claude-in-chrome__*` tools.

### Available Skills

- `/office-hours` - Office hours
- `/plan-ceo-review` - CEO review planning
- `/plan-eng-review` - Engineering review planning
- `/plan-design-review` - Design review planning
- `/design-consultation` - Design consultation
- `/design-shotgun` - Rapid design iteration
- `/design-html` - HTML design
- `/review` - Code review
- `/ship` - Ship code
- `/land-and-deploy` - Land PRs and deploy
- `/canary` - Canary deployments
- `/benchmark` - Benchmarking
- `/browse` - Web browsing (use this, not mcp tools)
- `/connect-chrome` - Connect Chrome
- `/qa` - Quality assurance
- `/qa-only` - QA only
- `/design-review` - Design review
- `/setup-browser-cookies` - Setup browser cookies
- `/setup-deploy` - Setup deployment
- `/setup-gbrain` - Setup gbrain
- `/retro` - Retrospectives
- `/investigate` - Investigation
- `/document-release` - Document release
- `/codex` - Codex
- `/cso` - CSO
- `/autoplan` - Automatic planning
- `/plan-devex-review` - Developer experience review planning
- `/devex-review` - Developer experience review
- `/careful` - Careful mode
- `/freeze` - Freeze
- `/guard` - Guard
- `/unfreeze` - Unfreeze
- `/gstack-upgrade` - Upgrade gstack
- `/learn` - Learn

### Usage

Run any skill with `/<skill-name>` or use `/gstack-upgrade` to keep gstack current.
