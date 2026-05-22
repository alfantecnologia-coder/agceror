# Keywords & Workflow Documentation

## 📋 Ringkasan Perubahan

### ✅ Yang Sudah Dilakukan

1. **Hapus Keywords dari package.json**
   - Sebelumnya: 1000+ keywords di package.json (tidak efektif untuk SEO)
   - Sekarang: Hanya 4 keywords umum untuk npm metadata
   - Keywords spesifik dipindahkan ke CSV files

2. **Tambah Framework-Specific Errors ke CSV**
   - **80 errors baru** ditambahkan dengan keywords yang targeted
   - Setiap error punya 5 keywords spesifik untuk SEO

3. **Fix GitHub Actions Workflows**
   - `generate-content.yml`: Path glossary → errors
   - `maintenance.yml`: Path glossary → errors, terms → errors

---

## 🗂️ Struktur Data CSV

### File CSV yang Ada:

| File | Framework/Category | Jumlah Errors | Status |
|------|-------------------|---------------|--------|
| `errors_4.csv` | HTTP 4xx Errors | 5 | ✅ Ready |
| `errors_5.csv` | HTTP 5xx Errors | 4 | ✅ Ready |
| `errors_a.csv` | Angular Errors | 10 | ✅ Ready |
| `errors_d.csv` | Database Errors | 6 | ✅ Ready |
| `errors_e.csv` | System Errors (ENOENT, EACCES, dll) | 6 | ✅ Ready |
| `errors_h.csv` | Performance Errors | 3 | ✅ Ready |
| `errors_i.csv` | Vite Errors | 10 | ✅ Ready |
| `errors_m.csv` | Misc Errors | TBD | 📝 To be added |
| `errors_n.csv` | Next.js Errors | 10 | ✅ Ready |
| `errors_r.csv` | React Errors | 10 | ✅ Ready |
| `errors_s.csv` | Astro Errors | 10 | ✅ Ready |
| `errors_t.csv` | TypeScript Errors | 10 | ✅ Ready |
| `errors_v.csv` | Vue Errors | 10 | ✅ Ready |
| `errors_w.csv` | Webpack Errors | 10 | ✅ Ready |

**Total: 104 errors siap untuk di-generate**

---

## 🎯 Format CSV

```csv
error_code,error_title,slug,category,status,priority,severity,keywords
```

### Contoh Entry:

```csv
Hydration failed,hydration-failed,react-hydration-failed,react-errors,pending,1,critical,"react hydration, hydration mismatch, SSR hydration, client server mismatch, hydration error"
```

### Field Explanation:

- **error_code**: Nama error yang user-friendly
- **error_title**: Title untuk internal tracking
- **slug**: URL-friendly identifier (akan jadi `/errors/{slug}`)
- **category**: Kategori error (react-errors, nextjs-errors, dll)
- **status**: `pending` | `done` | `skip` | `failed`
- **priority**: `1` (high) | `2` (normal)
- **severity**: `critical` | `warning`
- **keywords**: 5 keywords dipisah koma untuk SEO (dalam quotes)

---

## 🔄 Alur Generate Artikel

### 1. **Data Source (CSV Files)**
```
data/errors_*.csv
├── 104 errors total
├── Setiap error punya 5 keywords spesifik
└── Status: pending (siap di-generate)
```

### 2. **GitHub Actions Trigger**

#### Manual Trigger:
```bash
# Via GitHub UI: Actions → Generate Content → Run workflow
# Pilih batch size: 10-50
# Pilih priority: 1 atau 2 (optional)
```

#### Automatic Trigger:
```yaml
# Setiap hari jam 2 AM UTC
schedule:
  - cron: "0 2 * * *"
```

### 3. **Generate Process**

```bash
# Script akan:
1. Baca errors dari data/errors_*.csv (status=pending)
2. Generate artikel dengan AI (Groq/Gemini)
3. Validate dengan Quality Gate:
   - Word count: 500-900 words
   - Flesch-Kincaid Grade: ≤11
   - Required sections: 6 sections
4. Save ke: src/content/errors/{slug}.md
5. Update CSV status: pending → done
6. Commit & push changes
```

### 4. **Output Artikel**

```markdown
---
title: "404: 404 Not Found"
slug: "http-404-not-found"
error_code: "404 Not Found"
description: "Clear one-sentence description"
keywords: ["404", "not found", "missing resource", "HTTP 404", "broken link"]
category: "api-errors"
severity: "warning"
related_errors: ["http-400-bad-request", "http-403-forbidden"]
created_at: "2026-05-22T13:27:30Z"
updated_at: "2026-05-22T13:27:30Z"
author: "Error Fix Team"
schema_type: "HowTo"
---

## What is This Error?
[4-6 sentences explaining the error]

## Why Does This Happen?
[4-6 sentences explaining root causes]

## How to Fix It
[5-7 sentences with step-by-step solutions]

## Quick Workaround
[3-4 sentences for temporary fix]

## Prevention Tips
[3-5 sentences for best practices]

## Related Errors
[Links to related error articles]
```

### 5. **Build & Deploy**

```bash
# Astro build
npm run build

# Generate search index
npx pagefind --site dist

# Deploy to Cloudflare Pages
# Automatic via GitHub Actions on push to main
```

---

## 🚀 Cara Menggunakan

### Generate 20 Artikel (Default):
```bash
npm run generate:batch
# atau
python scripts/generate.py --batch 20
```

### Generate Priority 1 Errors:
```bash
npm run generate:priority1
# atau
python scripts/generate.py --batch 20 --priority 1
```

### Generate Random 10 Artikel:
```bash
npm run generate:random:10
# atau
python scripts/generate.py --random 10
```

### Dry Run (Test tanpa save):
```bash
npm run generate:dry-run
# atau
python scripts/generate.py --dry-run
```

---

## 📊 Monitoring & Maintenance

### Weekly Maintenance (Automatic):
```yaml
# Runs every Sunday at 3 AM UTC
- Scan duplicate slugs
- Check broken related_errors links
- Validate CSV format
- Generate statistics
```

### Manual Check:
```bash
# Via GitHub UI: Actions → Maintenance → Run workflow
```

### Statistics Output:
```
Errors by Status:
  - done: 0
  - pending: 104
  - skip: 0

Errors by Priority:
  - Priority 1: 104
  - Priority 2: 0

Errors by Category:
  - angular-errors: 10
  - api-errors: 9
  - astro-errors: 10
  - build-errors: 20
  - database-errors: 6
  - network-errors: 3
  - nextjs-errors: 10
  - performance-errors: 9
  - react-errors: 10
  - system-errors: 6
  - typescript-errors: 10
  - vue-errors: 10

Generated Articles: 0
```

---

## 🎨 SEO Strategy

### Keywords Placement:

1. **CSV Keywords** → Frontmatter `keywords` field
2. **Error Code** → Title & H1
3. **Category** → URL structure & breadcrumbs
4. **Related Errors** → Internal linking

### URL Structure:
```
https://agc-framework.com/errors/react-hydration-failed
https://agc-framework.com/errors/nextjs-module-not-found
https://agc-framework.com/errors/typescript-type-error
```

### Internal Linking:
- Setiap artikel link ke 3 related errors
- Automatic internal link generation via `scripts/internal_links.py`

---

## 🔧 Troubleshooting

### Error: "Module not found"
```bash
# Install dependencies
npm install
pip install -r requirements.txt
```

### Error: "AI API rate limit"
```bash
# Check secrets in GitHub:
# - GROQ_API_KEY
# - GEMINI_API_KEY
# - DAILY_LIMIT (default: 50000)
```

### Error: "Quality gate failed"
```bash
# Check logs/quality_failures.log
# Artikel akan di-retry dengan prompt yang lebih spesifik
```

---

## 📝 Next Steps

1. ✅ Keywords sudah dipindahkan ke CSV
2. ✅ GitHub Actions workflows sudah di-fix
3. ✅ 104 errors siap untuk di-generate
4. 🔄 **Ready to generate!** Run workflow via GitHub Actions
5. 📊 Monitor progress via GitHub Actions logs
6. 🚀 Deploy automatic setelah artikel ter-generate

---

## 🎯 Target

- **Phase 1**: Generate 104 errors yang sudah ada (1-2 minggu)
- **Phase 2**: Tambah 200+ errors lagi untuk coverage lengkap
- **Phase 3**: Optimize SEO & internal linking
- **Phase 4**: Add user feedback & rating system

---

**Last Updated**: 2026-05-22
**Status**: ✅ Ready for Production
