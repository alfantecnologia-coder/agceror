# AGC - Advanced Guide Center

A comprehensive troubleshooting portal for popular web frameworks. Provides step-by-step solutions, root cause analysis, and prevention tips for common errors in React, Next.js, Vue, Angular, Astro, and more.

Built with Astro, TailwindCSS, and automated content generation via Python scripts.

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- Groq or Gemini API key

### Setup

1. **Clone and install:**
   ```bash
   git clone <repo>
   cd AGC-WEBSITE
   npm install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Generate content:**
   ```bash
   npm run generate:batch
   ```

4. **Build and preview:**
   ```bash
   npm run build
   npm run preview
   ```

## Project Structure

```
AGC-WEBSITE/
├── src/content/errors/        ← Generated error .md articles
├── data/
│   └── errors_*.csv           ← Source of truth (per-letter files)
├── scripts/
│   ├── api_client.py          ← AI provider abstraction
│   ├── generate.py            ← Main content generation
│   ├── quality_gate.py        ← Content validation
│   └── markdown_writer.py     ← Safe file writing
├── src/
│   ├── components/
│   ├── layouts/
│   ├── pages/
│   └── styles/
├── prompts/
│   └── article.txt            ← AI prompt template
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
npm run generate:batch:10          # Generate 10 articles
npm run generate:batch:30          # Generate 30 articles
npm run generate:batch:50          # Generate 50 articles

# Generate random N articles (10-50)
npm run generate:random:10         # Random 10 articles
npm run generate:random:30         # Random 30 articles
npm run generate:random:50         # Random 50 articles

# Generate only priority 1 errors
npm run generate:priority1         # 20 priority 1 errors
npm run generate:priority1:50      # 50 priority 1 errors

# Regenerate single error
npm run generate:single -- http-404-not-found

# Preview without writing files
npm run generate:dry-run
```

### Site Development

```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Batch Size Options

**Range:** 10-50 articles per run

**Default:** 20 articles

**Examples:**
- Small batch: `npm run generate:batch:10` (10 articles)
- Medium batch: `npm run generate:batch:20` (20 articles)
- Large batch: `npm run generate:batch:50` (50 articles)

**Random generation:**
- `npm run generate:random:30` — Generate 30 random pending errors
- Useful for testing different error combinations

## Data Management

### errors CSV Format (Per-Letter Files)

```csv
error_code,error_title,slug,category,status,priority,severity,keywords
404 Not Found,404-not-found,http-404-not-found,api-errors,pending,1,warning,"404, not found, missing resource"
ENOENT,ENOENT - No such file or directory,enoent-file-not-found,system-errors,pending,1,critical,"file not found, missing file"
```

**Fields:**
- `error_code`: Standard error code (HTTP 404, ENOENT, etc.)
- `error_title`: Human-readable error name
- `slug`: URL-safe identifier (lowercase, hyphenated)
- `category`: Error category (api-errors, database-errors, network-errors, auth-errors, config-errors, performance-errors, system-errors, dependency-errors)
- `status`: pending | done | failed
- `priority`: 1 (generate first) | 2 (secondary)
- `severity`: critical | warning | info
- `keywords`: Comma-separated search terms

## Content Generation Pipeline

1. **Read** pending errors from `data/errors_*.csv`
2. **Check** if markdown file already exists (dedup)
3. **Generate** via AI provider (Groq or Gemini)
4. **Validate** with quality gate checks (6 required sections)
5. **Write** to `src/content/errors/[slug].md`
6. **Update** CSV status to `done`

## Quality Gate Checks

Every generated error guide must pass:
- ✓ 500–900 words
- ✓ Flesch-Kincaid grade ≤ 11
- ✓ All 6 required sections present
- ✓ No AI clichés (delve, leverage, etc.)
- ✓ No generic intro patterns
- ✓ Valid frontmatter with error_code and category
- ✓ Description ≤ 160 characters

Failed articles are logged to `logs/quality_failures.log` and retried once.

## Article Structure

Each error troubleshooting guide follows this template:

```markdown
---
title: "404: Not Found"
slug: "http-404-not-found"
error_code: "404"
description: "A brief explanation of what 404 means and when it occurs."
keywords: ["404", "not found", "missing resource"]
category: "api-errors"
severity: "warning"
related_errors: ["http-500-error", "http-503-unavailable"]
created_at: "2026-05-13T00:00:00Z"
updated_at: "2026-05-13T00:00:00Z"
author: "Error Fix Team"
schema_type: "HowTo"
---

## What is This Error?

[Clear explanation of what the error means and when it occurs. 4–6 sentences.]

## Why Does This Happen?

[Root causes and common scenarios. 4–6 sentences with 2–3 causes explained.]

## How to Fix It

[Step-by-step solutions. 5–7 sentences or numbered steps with specific commands/configs.]

## Quick Workaround

[Temporary fix while working on the root cause. 3–4 sentences with caveats.]

## Prevention Tips

[How to avoid this error in the future. 3–5 sentences with best practices.]

## Related Errors

[Comma-separated list of related error slugs]
```

## API Providers

### Groq (Default)

```bash
AI_PROVIDER=groq
GROQ_API_KEY=your_key
```

Model: `llama-3.3-70b-versatile`

### Gemini

```bash
AI_PROVIDER=gemini
GEMINI_API_KEY=your_key
```

Model: `gemini-2.0-flash`

### Multiple API Keys (Rotation)

To avoid rate limits, configure multiple API keys separated by commas or pipes:

```bash
# Comma-separated
GROQ_API_KEY=key1,key2,key3

# Pipe-separated
GROQ_API_KEY=key1|key2|key3
```

**How it works:**
1. Starts with first key
2. On rate limit, automatically rotates to next key
3. Retries with new key
4. Cycles through all keys
5. Logs all rotations to `logs/api_rotation.log`

**Example with 3 Groq keys:**
```bash
GROQ_API_KEY=gsk_abc123,gsk_def456,gsk_ghi789
```

Each key gets its own quota, so 3 keys = 3x the generation capacity.

## Logging

- `logs/usage.log` — Token usage per generation
- `logs/writes.log` — File write operations
- `logs/quality_failures.log` — Failed quality gate checks

## Deployment

### Cloudflare Pages

```bash
# Build command
npm run build && npx pagefind --site dist

# Output directory
dist/
```

**Environment variables:**
```
NODE_VERSION=18
```

## Error Categories

**8 Core Categories:**
- `react-errors` — React hooks, state management, rendering issues
- `nextjs-errors` — Next.js routing, SSR/SSG, API routes
- `vue-errors` — Vue composition API, reactivity, lifecycle
- `angular-errors` — Angular modules, dependency injection, routing
- `astro-errors` — Astro components, content collections, integrations
- `build-errors` — Webpack, Vite, bundling, compilation issues
- `deployment-errors` — Vercel, Netlify, Cloudflare deployment issues
- `typescript-errors` — Type errors, configuration, strict mode

## SEO

- Schema markup: `HowTo` + `Article` JSON-LD
- Meta tags: title, description, canonical
- Robots.txt: allows indexing, disallows scripts/data
- Sitemaps: split by alphabet (coming soon)
- RSS feed: 50 latest articles (coming soon)

## E-E-A-T

- ✓ Clear editorial mission on `/about`
- ✓ Author byline: "Error Fix Team"
- ✓ Editorial note: "Reviewed for clarity and accuracy"
- ✓ `datePublished` and `dateModified` visible
- ✓ Contact mechanism: email link
- ✓ Privacy Policy and Terms pages

## Troubleshooting

### Generation fails with rate limit
- Increase `DAILY_LIMIT` in `.env`
- Retry after 1 hour
- Switch to different provider

### Quality gate rejects articles
- Check `logs/quality_failures.log` for reason
- Adjust prompt in `prompts/article.txt`
- Regenerate with `npm run generate:single`

### Build fails
- Ensure all `.md` files have valid frontmatter
- Check for broken links in related_errors
- Run `npm run build` with `--verbose` flag

## Contributing

1. Add new errors to the appropriate `data/errors_{letter}.csv` file
2. Set `status=pending`, `priority=1` or `2`, and `severity=critical/warning/info`
3. Run `npm run generate:batch`
4. Review generated articles in `src/content/errors/`
5. Commit and push

## License

MIT
