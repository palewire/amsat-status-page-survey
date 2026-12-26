"""Analyze AMSAT Satellite Status Page survey responses."""

from __future__ import annotations

import csv
import re
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from amsat_survey.config import (
    CANDIDATE_TERMS_CSV,
    DEVICE_COUNTS_CSV,
    FORM_URL,
    FREQUENCY_COUNTS_CSV,
    PROCESSED_DIR,
    RAW_RESPONSES_CSV,
    REDACTED_RESPONSES_CSV,
    REPORTS_DIR,
    RESPONSE_THEME_CODES_CSV,
    REVIEW_EXCERPTS_CSV,
    SHEET_URL,
    STATUS_PAGE_URL,
    SUMMARY_REPORT,
    THEME_CODEBOOK_CSV,
    THEME_COUNTS_CSV,
)

if TYPE_CHECKING:
    from pathlib import Path

TIMESTAMP_COLUMN = "Timestamp"
CONTACT_COLUMN = (
    "Would you be willing to chat for 15 minutes about how you use the page? "
    "If so, list your name and email here."
)
FREQUENCY_COLUMN = "How often do you check the AMSAT Satellite Status Page?"
DEVICE_COLUMN = "On which device do you usually access this page?"
FREE_TEXT_COLUMNS = [
    "What do you primarily use this page for?",
    "What's the most frustrating thing about the current page, if anything?",
    "If we could make exactly one improvement, which would have the biggest impact for you?",
    "Are there features from other satellite tools that you wish this site had?",
    "Can you think of data we should be collecting that we are not?",
]


@dataclass(frozen=True)
class Theme:
    """A provisional qualitative theme and its seed terms."""

    name: str
    seed_terms: tuple[str, ...]
    description: str


@dataclass(frozen=True)
class ThemeCode:
    """One coded excerpt from one response."""

    response_id: int
    column: str
    excerpt: str
    theme: str
    matched_terms: tuple[str, ...]


STOPWORDS = {
    "about",
    "active",
    "after",
    "also",
    "and",
    "are",
    "before",
    "but",
    "can",
    "checking",
    "could",
    "current",
    "data",
    "for",
    "from",
    "good",
    "had",
    "has",
    "have",
    "heard",
    "if",
    "into",
    "just",
    "like",
    "more",
    "need",
    "not",
    "page",
    "report",
    "reports",
    "sat",
    "satellite",
    "satellites",
    "see",
    "status",
    "that",
    "the",
    "there",
    "this",
    "to",
    "use",
    "what",
    "when",
    "which",
    "with",
    "would",
    "you",
}


def read_responses(path: Path = RAW_RESPONSES_CSV) -> list[dict[str, str]]:
    """Read non-empty response rows from the raw CSV.

    Args:
        path: CSV file to read.

    Returns:
        One dictionary per response that has a timestamp.
    """
    with path.open(newline="", encoding="utf-8-sig") as csv_file:
        rows = list(csv.DictReader(csv_file))
    return [row for row in rows if row.get(TIMESTAMP_COLUMN, "").strip()]


def combined_free_text(row: dict[str, str]) -> str:
    """Return the respondent's combined free-text answers."""
    return " ".join(row.get(column, "") for column in FREE_TEXT_COLUMNS).casefold()


def load_themes(path: Path = THEME_CODEBOOK_CSV) -> list[Theme]:
    """Load the editable seed codebook.

    Args:
        path: Codebook CSV file to read.

    Returns:
        One theme for each row in the codebook.
    """
    with path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return [
            Theme(
                name=row["theme"].strip(),
                seed_terms=tuple(
                    term.strip().casefold() for term in row["seed_terms"].split(";") if term.strip()
                ),
                description=row["description"].strip(),
            )
            for row in reader
        ]


def matched_terms(text: str, theme: Theme) -> tuple[str, ...]:
    """Return seed terms that appear in the text."""
    normalized = text.casefold()
    return tuple(term for term in theme.seed_terms if term in normalized)


def redact_text(value: str) -> str:
    """Redact email addresses from text fields used in review outputs.

    Args:
        value: Text that may contain email addresses.

    Returns:
        The text with each email address replaced by a placeholder.
    """
    return re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email redacted]", value)


def themes_for_response(row: dict[str, str], themes: list[Theme] | None = None) -> set[str]:
    """Classify one response into zero or more qualitative themes.

    Args:
        row: One survey response.
        themes: Themes to check. Loads the codebook when not given.

    Returns:
        The names of the themes whose seed terms appear in the response.
    """
    active_themes = themes if themes is not None else load_themes()
    text = combined_free_text(row)
    return {theme.name for theme in active_themes if matched_terms(text, theme)}


def count_values(rows: list[dict[str, str]], column: str) -> Counter[str]:
    """Count non-empty values in a response column.

    Args:
        rows: Survey responses.
        column: Name of the column to count.

    Returns:
        How many times each trimmed, non-empty value appears.
    """
    return Counter(row.get(column, "").strip() for row in rows if row.get(column, "").strip())


def code_excerpts(rows: list[dict[str, str]], themes: list[Theme]) -> list[ThemeCode]:
    """Code each free-text excerpt using the current seed codebook.

    Args:
        rows: Survey responses.
        themes: Themes to match against each excerpt.

    Returns:
        One code for every excerpt and theme that match, with email addresses redacted.
    """
    codes: list[ThemeCode] = []
    for response_id, row in enumerate(rows, start=1):
        for column in FREE_TEXT_COLUMNS:
            excerpt = row.get(column, "").strip()
            if not excerpt:
                continue
            redacted_excerpt = redact_text(excerpt)
            for theme in themes:
                terms = matched_terms(excerpt, theme)
                if terms:
                    codes.append(
                        ThemeCode(
                            response_id=response_id,
                            column=column,
                            excerpt=redacted_excerpt,
                            theme=theme.name,
                            matched_terms=terms,
                        )
                    )
    return codes


def count_themes(codes: list[ThemeCode]) -> Counter[str]:
    """Count qualitative themes across all responses.

    Args:
        codes: Coded excerpts.

    Returns:
        The number of responses that mention each theme.
    """
    counts: Counter[str] = Counter()
    response_themes = {(code.response_id, code.theme) for code in codes}
    counts.update(theme for _, theme in response_themes)
    return counts


def redact_contact(value: str) -> str:
    """Return a privacy-preserving indicator for optional contact details."""
    normalized = value.strip()
    if not normalized or normalized.casefold() in {"no", "n/a", "na", "none"}:
        return ""
    if re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", normalized):
        return "[contact provided]"
    return "[response provided]"


def write_count_csv(path: Path, label: str, counts: Counter[str]) -> None:
    """Write a two-column count table."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([label, "count"])
        writer.writerows(counts.most_common())


def write_theme_codes(path: Path, codes: list[ThemeCode]) -> None:
    """Write coded excerpts for qualitative review."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["response_id", "column", "theme", "matched_terms", "excerpt"])
        for code in codes:
            writer.writerow([
                code.response_id,
                code.column,
                code.theme,
                "; ".join(code.matched_terms),
                code.excerpt,
            ])


def write_uncoded_excerpts(
    path: Path,
    rows: list[dict[str, str]],
    codes: list[ThemeCode],
) -> None:
    """Write non-empty excerpts that did not match the current seed codebook."""
    coded_locations = {(code.response_id, code.column) for code in codes}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["response_id", "column", "excerpt"])
        for response_id, row in enumerate(rows, start=1):
            for column in FREE_TEXT_COLUMNS:
                excerpt = row.get(column, "").strip()
                if excerpt and (response_id, column) not in coded_locations:
                    writer.writerow([response_id, column, redact_text(excerpt)])


def candidate_terms(rows: list[dict[str, str]]) -> Counter[str]:
    """Extract frequent one- and two-word terms for bottom-up codebook review.

    Args:
        rows: Survey responses.

    Returns:
        How many times each word or word pair appears in the free text.
    """
    counts: Counter[str] = Counter()
    for row in rows:
        tokens = [
            token
            for token in re.findall(r"[a-z0-9][a-z0-9-]*", combined_free_text(row))
            if len(token) > 2 and token not in STOPWORDS
        ]
        counts.update(tokens)
        counts.update(f"{first} {second}" for first, second in pairwise(tokens) if first != second)
    return counts


def write_redacted_responses(rows: list[dict[str, str]], path: Path) -> None:
    """Write responses with contact details redacted.

    Args:
        rows: Survey responses.
        path: CSV file to write.

    Raises:
        ValueError: If there are no responses to write.
    """
    if not rows:
        raise ValueError("No responses to write.")

    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            redacted = dict(row)
            redacted[CONTACT_COLUMN] = redact_contact(redacted.get(CONTACT_COLUMN, ""))
            writer.writerow(redacted)


def markdown_count_table(counts: Counter[str], label: str) -> str:
    """Render a small Markdown count table.

    Args:
        counts: Counts to show, most common first.
        label: Heading for the first column.

    Returns:
        The table as Markdown text.
    """
    lines = [f"| {label} | Responses |", "|---|---:|"]
    lines.extend(f"| {name} | {count} |" for name, count in counts.most_common())
    return "\n".join(lines)


def write_summary(
    rows: list[dict[str, str]],
    theme_counts: Counter[str],
    device_counts: Counter[str],
    frequency_counts: Counter[str],
    path: Path = SUMMARY_REPORT,
) -> None:
    """Write the human-readable survey summary."""
    contact_count = sum(1 for row in rows if redact_contact(row.get(CONTACT_COLUMN, "")))
    top_themes = theme_counts.most_common(8)
    hypothesis_lines = [
        (
            "1. Filtering is a strong candidate, especially mode/type filters such as FM, "
            "linear/SSB, digi, and SSTV."
        ),
        "2. Mobile report-detail interaction and dense status rows deserve review.",
        (
            "3. A low-clutter default view may help, provided the all-satellites view "
            "remains available."
        ),
        (
            "4. Colors and spacing should be evaluated together because respondents "
            "describe both as scanability issues."
        ),
        (
            "5. Report validation and submission context appear as a smaller but "
            "actionable quality-control theme."
        ),
    ]

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n\n".join([
            "# AMSAT Status Page User Survey Summary",
            (
                f"Analyzed {len(rows)} non-empty responses from the public survey "
                f"response sheet. {contact_count} respondents provided optional "
                "follow-up contact information; contact details are redacted from "
                "processed outputs."
            ),
            "## Sources",
            (
                f"- Status page: {STATUS_PAGE_URL}\n"
                f"- Questions/form: {FORM_URL}\n"
                f"- Responses: {SHEET_URL}"
            ),
            "## Method",
            (
                "The theme table is provisional. Themes are loaded from "
                "`config/theme_codebook.csv`, matched with seed terms, and backed by "
                "redacted coded excerpts in "
                "`data/processed/response_theme_codes.csv`. Unmatched excerpts are "
                "written to `data/processed/review_excerpts_uncoded.csv` so the "
                "codebook can be revised from the responses rather than locked to "
                "the first taxonomy."
            ),
            "## Working Product Hypotheses",
            "\n".join(hypothesis_lines),
            "## Provisional Coded Themes",
            markdown_count_table(Counter(dict(top_themes)), "Theme"),
            "## Device Distribution",
            markdown_count_table(device_counts, "Device"),
            "## Visit Frequency",
            markdown_count_table(frequency_counts, "Frequency"),
            "## Notes",
            (
                "A response can count toward multiple themes, so totals do not sum "
                "to the number of responses. Treat the table as a review queue, not "
                "as final survey truth. Review the coded excerpts, uncoded excerpts, "
                "and candidate terms before making final product decisions."
            ),
        ])
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    """Run the survey analysis pipeline."""
    rows = read_responses()
    themes = load_themes()
    codes = code_excerpts(rows, themes)
    theme_counts = count_themes(codes)
    device_counts = count_values(rows, DEVICE_COLUMN)
    frequency_counts = count_values(rows, FREQUENCY_COLUMN)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    write_redacted_responses(rows, REDACTED_RESPONSES_CSV)
    write_count_csv(THEME_COUNTS_CSV, "theme", theme_counts)
    write_theme_codes(RESPONSE_THEME_CODES_CSV, codes)
    write_uncoded_excerpts(REVIEW_EXCERPTS_CSV, rows, codes)
    write_count_csv(CANDIDATE_TERMS_CSV, "term", candidate_terms(rows))
    write_count_csv(DEVICE_COUNTS_CSV, "device", device_counts)
    write_count_csv(FREQUENCY_COUNTS_CSV, "frequency", frequency_counts)
    write_summary(rows, theme_counts, device_counts, frequency_counts)

    print(f"Analyzed {len(rows)} responses.")
    print(f"Wrote {SUMMARY_REPORT}")


if __name__ == "__main__":
    main()
