"""Prepare static data files for the Observable Framework site."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SITE_DATA = PROJECT_ROOT / "site" / "data"
SUMMARY_SOURCE = PROJECT_ROOT / "reports" / "llm_summaries"

FILES = {
    PROJECT_ROOT / "data" / "processed" / "theme_counts.csv": SITE_DATA / "theme_counts.csv",
    PROJECT_ROOT / "data" / "processed" / "device_counts.csv": SITE_DATA / "device_counts.csv",
    PROJECT_ROOT / "data" / "processed" / "frequency_counts.csv": (
        SITE_DATA / "frequency_counts.csv"
    ),
}

SUMMARY_FILES = [
    "what-do-you-primarily-use-this-page-for.xhigh.json",
    "what-s-the-most-frustrating-thing-about-the-current-page-if-anything.medium.json",
    "if-we-could-make-exactly-one-improvement-which-would-have-the-biggest-impact-for.high.json",
    "are-there-features-from-other-satellite-tools-that-you-wish-this-site-had.xhigh.json",
    "can-you-think-of-data-we-should-be-collecting-that-we-are-not.xhigh.json",
]


def copy_file(source: Path, destination: Path) -> None:
    """Copy a source file into the site data directory.

    Args:
        source: File to copy.
        destination: Where to put the copy. Parent folders are created.

    Raises:
        FileNotFoundError: If the source file does not exist.
    """
    if not source.exists():
        raise FileNotFoundError(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def copy_public_summary_json(source: Path, destination: Path) -> None:
    """Copy summary JSON without the individual answer payload.

    Args:
        source: Summary JSON file to read.
        destination: Where to write the trimmed JSON.

    Raises:
        FileNotFoundError: If the source file does not exist.
    """
    if not source.exists():
        raise FileNotFoundError(source)
    payload = json.loads(source.read_text(encoding="utf-8"))
    payload.pop("answers", None)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    """Copy processed analysis artifacts into the site data tree."""
    for source, destination in FILES.items():
        copy_file(source, destination)

    summary_dir = SITE_DATA / "llm_summaries"
    for file_name in SUMMARY_FILES:
        copy_public_summary_json(SUMMARY_SOURCE / file_name, summary_dir / file_name)


if __name__ == "__main__":
    main()
