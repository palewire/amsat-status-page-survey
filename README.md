# AMSAT Status User Survey Analysis

Observable Framework site and analysis workflow for the AMSAT Satellite Status
Page user survey.

Published site: https://palewire.github.io/amsat-status-page-survey/

This repository analyzes user feedback for the AMSAT Satellite Status Page:

https://amsat.org/status/

The source survey responses are in a public Google Sheet. The sheet includes names
and email addresses in the follow-up contact field, so raw responses are fetched
locally into `data/raw/` and are intentionally not tracked in git.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m amsat_survey.fetch
python -m amsat_survey.analyze
```

Generated outputs:

- `reports/summary.md` - executive summary and working product hypotheses.
- `data/processed/theme_counts.csv` - provisional coded theme frequency table.
- `data/processed/device_counts.csv` - access device distribution.
- `data/processed/frequency_counts.csv` - visit frequency distribution.

Local-only generated outputs:

- `data/processed/responses_redacted.csv` - row-level response data with contact
  details redacted.
- `data/processed/response_theme_codes.csv` - row-level evidence excerpts behind
  each coded theme.
- `data/processed/review_excerpts_uncoded.csv` - non-empty excerpts that did not
  match the current codebook and need human review.
- `data/processed/candidate_terms.csv` - frequent terms and two-word phrases to
  support bottom-up codebook revisions.

## Qualitative Coding Workflow

The theme codebook lives at `config/theme_codebook.csv`. It is intentionally
editable and provisional. The analysis uses seed terms only to create a first
review queue; it does not claim that the seed taxonomy is complete.

A good review loop is:

1. Run `python -m amsat_survey.analyze`.
2. Read `data/processed/response_theme_codes.csv` to check whether coded
   excerpts support each theme.
3. Read `data/processed/review_excerpts_uncoded.csv` and
   `data/processed/candidate_terms.csv` for themes the seed codebook missed.
4. Edit `config/theme_codebook.csv` and rerun the analysis.
5. Only promote repeated, well-supported themes into final recommendations.

## LLM Column Summarization Workflow

Use this when you want an LLM to summarize all non-empty loose-text answers from
one survey column. The script redacts email addresses and refuses to summarize
the optional contact-details column.

List available columns:

```bash
python -m amsat_survey.llm_summarize --list-columns
```

Preview the exact prompt without calling the API:

```bash
python -m amsat_survey.llm_summarize \
  --column "What's the most frustrating thing about the current page, if anything?" \
  --dry-run
```

Preview prompts for every loose-text column:

```bash
python -m amsat_survey.llm_summarize --all-free-text --dry-run
```

Call the LiteLLM API and write Markdown/JSON outputs under
`reports/llm_summaries/`:

```bash
cat > .env <<'EOF'
LITELLM_API_KEY="..."
LITELLM_BASE_URL="http://localhost:4000"
LITELLM_MODEL="openai/gpt-4.1-mini"
LITELLM_USER_AGENT="amsat-status-user-survey/0.1"
EOF
python -m pip install -e ".[llm]"
python -m amsat_survey.llm_summarize \
  --column "What's the most frustrating thing about the current page, if anything?"
```

Summarize every loose-text column as separate Markdown/JSON files:

```bash
python -m amsat_survey.llm_summarize --all-free-text
```

Run a reasoning-model pass, when the LiteLLM endpoint supports the selected
model and reasoning-effort field:

```bash
python -m amsat_survey.llm_summarize \
  --all-free-text \
  --model openai/gpt-5.5 \
  --reasoning-effort xhigh \
  --max-tokens 4000
```

The script loads `.env` automatically, then reads `LITELLM_API_KEY`,
`LITELLM_BASE_URL`, `LITELLM_MODEL`, `LITELLM_USER_AGENT`, `SSL_CERT_FILE`, and
`REQUESTS_CA_BUNDLE`. Set the certificate variables only if your local network
requires a custom CA bundle. You can override the LiteLLM settings with
`--base-url`, `--model`, `--user-agent`, `--reasoning-effort`, or `--env-file`.
Dry-run prompt files and full JSON response artifacts are ignored by git because
they contain the answer payload sent to the model.

## Static Findings Website

The repository includes an Observable Framework site in `site/` for presenting
findings to a broader audience. The site uses static, redacted artifacts copied
from `data/processed/` and `reports/llm_summaries/`. The site copies only the
summary portion of the LLM JSON files, not the individual answer payloads.

Refresh the site data after regenerating analysis outputs:

```bash
npm run prepare:site-data
```

Build the static site:

```bash
npm install
npm run build
```

Preview locally:

```bash
npm run preview -- --host 127.0.0.1 --port 3000
```

The GitHub Actions workflow in `.github/workflows/deploy.yml` builds `dist/` and
publishes it to GitHub Pages. In the repository settings, set Pages to deploy
from GitHub Actions.

## Current Survey Sources

- Questions/form: https://forms.gle/hWmtAt52ALpvhFU29
- Responses: https://docs.google.com/spreadsheets/d/1NS1K2VylokLPPBWOb-JR-cIQQQtQFcM2qg4Rdv6WpgA/edit?usp=sharing

## Repository Layout

```text
src/amsat_survey/       Python package for fetching and analysis
config/                 Editable qualitative coding seed codebook
data/raw/               Local-only source extracts with potential PII
data/processed/         Redacted tables and aggregate outputs
reports/                Human-readable analysis reports
site/                   Observable Framework source for GitHub Pages
tests/                  Unit tests for parsing and theme classification
```

## Privacy Note

The response sheet contains optional contact information. Do not commit
`data/raw/`, row-level processed excerpts, full LLM JSON artifacts, prompt
files, or reports that include raw contact details. The analysis pipeline
redacts the follow-up contact field before writing processed CSV output, but the
row-level text artifacts are still kept local-only by default.
