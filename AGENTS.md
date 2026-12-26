# Agent Guide

This repository analyzes responses to a survey about the AMSAT Satellite Status
Page. It has a Python analysis package and an Observable Framework site.
Pushing to `main` deploys the site to GitHub Pages.

## Repository Structure

- `src/amsat_survey/`: The Python analysis code (fetch, analyze, LLM summaries).
- `tests/`: The pytest tests.
- `scripts/`: Helpers, including the one that prepares data for the site.
- `site/`: The Observable Framework pages.
- `data/` and `reports/`: Inputs and generated results. Do not edit or
  regenerate them by hand. Raw responses contain contact details and are never
  committed.
- `config/`: The theme codebook.
- `Makefile`: Setup and check commands.

## Setup

- Use `uv` for Python and `npm` for the site. Run `make install` to set up both.
- Run `make check` before you commit. It runs lint, a format check, strict
  `mypy` and the tests.
- Build the site with `make site` (or `npm run build`).
- The pre-commit hooks also run on commit.

## Rules

- Do not change analysis results, output files or file formats unless the task
  asks for it. Never run the fetch or analysis commands just to test a change.
- Never run `python -m amsat_survey.llm_summarize` without `--dry-run`. It calls
  a paid model API.
- Never commit raw survey data or anything with names or email addresses.
- Keep `mypy` strict. Write Google-style docstrings for every function, with
  Args, Returns and Raises where they apply.
- Use type hints in the short form (`list`, `X | None`).
- Prefer a per-line `# noqa: RULE  # reason` over a risky rewrite.
- Be careful with the deploy workflow. A push to `main` changes the live site.
- Never read, print or commit `.env` files.
