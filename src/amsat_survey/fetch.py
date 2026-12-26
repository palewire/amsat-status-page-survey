"""Fetch survey responses from the public Google Sheet."""

from __future__ import annotations

import urllib.request
from typing import cast

from amsat_survey.config import RAW_RESPONSES_CSV, SHEET_CSV_URL


def fetch_responses() -> str:
    """Download the response CSV and return the decoded text.

    Returns:
        The CSV text, decoded as UTF-8 with any byte order mark removed.
    """
    request = urllib.request.Request(  # noqa: S310  # URL comes from fixed config, https
        SHEET_CSV_URL,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310  # fixed config URL
        data = cast("bytes", response.read())
    return data.decode("utf-8-sig")


def main() -> None:
    """Fetch the raw response CSV into data/raw."""
    csv_text = fetch_responses()
    RAW_RESPONSES_CSV.parent.mkdir(parents=True, exist_ok=True)
    RAW_RESPONSES_CSV.write_text(csv_text, encoding="utf-8")
    print(f"Wrote {RAW_RESPONSES_CSV}")


if __name__ == "__main__":
    main()
