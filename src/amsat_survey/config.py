"""Project configuration constants."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SHEET_ID = "1NS1K2VylokLPPBWOb-JR-cIQQQtQFcM2qg4Rdv6WpgA"
FORM_URL = "https://forms.gle/hWmtAt52ALpvhFU29"
STATUS_PAGE_URL = "https://amsat.org/status/"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit?usp=sharing"
SHEET_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&gid=0"

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
LLM_SUMMARY_DIR = REPORTS_DIR / "llm_summaries"

RAW_RESPONSES_CSV = RAW_DIR / "responses.csv"
THEME_CODEBOOK_CSV = PROJECT_ROOT / "config" / "theme_codebook.csv"
REDACTED_RESPONSES_CSV = PROCESSED_DIR / "responses_redacted.csv"
THEME_COUNTS_CSV = PROCESSED_DIR / "theme_counts.csv"
RESPONSE_THEME_CODES_CSV = PROCESSED_DIR / "response_theme_codes.csv"
CANDIDATE_TERMS_CSV = PROCESSED_DIR / "candidate_terms.csv"
REVIEW_EXCERPTS_CSV = PROCESSED_DIR / "review_excerpts_uncoded.csv"
DEVICE_COUNTS_CSV = PROCESSED_DIR / "device_counts.csv"
FREQUENCY_COUNTS_CSV = PROCESSED_DIR / "frequency_counts.csv"
SUMMARY_REPORT = REPORTS_DIR / "summary.md"
