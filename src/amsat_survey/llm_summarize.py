"""Summarize one survey column with an LLM."""

from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol, cast, runtime_checkable

from amsat_survey.analyze import CONTACT_COLUMN, FREE_TEXT_COLUMNS, read_responses, redact_text
from amsat_survey.config import LLM_SUMMARY_DIR, RAW_RESPONSES_CSV

DEFAULT_LITELLM_BASE_URL = "http://localhost:4000"
DEFAULT_LITELLM_MODEL = "openai/gpt-4.1-mini"
DEFAULT_USER_AGENT = "amsat-status-user-survey/0.1"


@dataclass(frozen=True)
class TextAnswer:
    """One redacted answer from one survey response."""

    response_id: int
    text: str


@dataclass(frozen=True)
class ColumnSummary:
    """Structured summary returned by the model."""

    column: str
    response_count: int
    summary: str
    recurring_themes: list[str]
    notable_minority_views: list[str]
    suggested_follow_up_questions: list[str]
    product_implications: list[str]
    representative_response_ids: list[int]
    caveats: list[str]


@runtime_checkable
class ChatCompletionsClient(Protocol):
    """Subset of an HTTP client used for chat-completions requests."""

    def post(
        self,
        url: str,
        *,
        headers: dict[str, str],
        json: dict[str, object],
    ) -> Any:  # noqa: ANN401  # the response type depends on the HTTP client
        """Post a JSON request and return an HTTP response.

        Args:
            url: Address to post to.
            headers: HTTP headers to send.
            json: Body to send, encoded as JSON.

        Returns:
            The HTTP response object from the client.
        """


def slugify(value: str) -> str:
    """Make a filesystem-safe slug from a column label.

    Args:
        value: Column label.

    Returns:
        Lowercase text with dashes between words, at most 80 characters.
        Falls back to "column" when nothing is left.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return slug[:80] or "column"


def collect_answers(
    column: str,
    source_path: Path = RAW_RESPONSES_CSV,
    limit: int | None = None,
) -> list[TextAnswer]:
    """Collect non-empty redacted answers from a source column.

    Args:
        column: Exact column heading to collect.
        source_path: CSV file to read.
        limit: Keep only the first N answers when given.

    Returns:
        The non-empty answers with email addresses redacted.

    Raises:
        ValueError: If the column is the contact-details column or is not in the file.
    """
    if column == CONTACT_COLUMN:
        raise ValueError("Refusing to summarize the contact-details column.")

    rows = read_responses(source_path)
    if rows and column not in rows[0]:
        available = "\n".join(f"- {name}" for name in rows[0])
        raise ValueError(f"Unknown column: {column}\n\nAvailable columns:\n{available}")

    answers = [
        TextAnswer(response_id=response_id, text=redact_text(row[column].strip()))
        for response_id, row in enumerate(rows, start=1)
        if row.get(column, "").strip()
    ]
    return answers[:limit] if limit is not None else answers


def build_prompt(column: str, answers: list[TextAnswer]) -> str:
    """Build the user prompt sent to the model.

    Args:
        column: Column heading being summarized.
        answers: Answers to include.

    Returns:
        The prompt text.
    """
    answer_lines = "\n".join(
        f"{answer.response_id}. {answer.text.replace(chr(10), ' ')}" for answer in answers
    )
    return (
        "Summarize one free-text column from the AMSAT Satellite Status Page user survey.\n\n"
        f"Column: {column}\n"
        f"Non-empty answers: {len(answers)}\n\n"
        "Instructions:\n"
        "- Stay grounded in the supplied answers only.\n"
        "- Preserve disagreement and minority views; do not force consensus.\n"
        "- Use response IDs, not names or contact details, when pointing to evidence.\n"
        "- Distinguish product implications from direct user requests.\n"
        "- Keep caveats explicit, including sample-size or ambiguity concerns.\n\n"
        "Answers:\n"
        f"{answer_lines}"
    )


def system_prompt() -> str:
    """Return the system prompt used for column summarization."""
    return (
        "You are helping analyze user-research survey responses. "
        "Be evidence-driven, concise, and careful about uncertainty. "
        "Return JSON that matches the provided schema."
    )


def summary_schema() -> dict[str, object]:
    """Return the JSON schema for structured model output."""
    return {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "summary",
            "recurring_themes",
            "notable_minority_views",
            "suggested_follow_up_questions",
            "product_implications",
            "representative_response_ids",
            "caveats",
        ],
        "properties": {
            "summary": {"type": "string"},
            "recurring_themes": {"type": "array", "items": {"type": "string"}},
            "notable_minority_views": {"type": "array", "items": {"type": "string"}},
            "suggested_follow_up_questions": {
                "type": "array",
                "items": {"type": "string"},
            },
            "product_implications": {"type": "array", "items": {"type": "string"}},
            "representative_response_ids": {
                "type": "array",
                "items": {"type": "integer"},
            },
            "caveats": {"type": "array", "items": {"type": "string"}},
        },
    }


def build_chat_payload(
    column: str,
    answers: list[TextAnswer],
    model: str,
    max_tokens: int,
    reasoning_effort: str | None = None,
) -> dict[str, object]:
    """Build an OpenAI-compatible chat-completions payload.

    Args:
        column: Column heading being summarized.
        answers: Answers to include in the prompt.
        model: Model name.
        max_tokens: Most tokens the model may return.
        reasoning_effort: Optional reasoning effort to pass through.

    Returns:
        The request body as a dictionary.
    """
    payload: dict[str, object] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt()},
            {"role": "user", "content": build_prompt(column, answers)},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "column_summary",
                "strict": True,
                "schema": summary_schema(),
            },
        },
        "max_tokens": max_tokens,
    }
    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort
    return payload


def parse_summary_json(output_text: str) -> dict[str, object]:
    """Parse structured summary JSON.

    Args:
        output_text: JSON text returned by the model.

    Returns:
        The parsed JSON object.

    Raises:
        ValueError: If the JSON is not an object.
    """
    parsed = json.loads(output_text)
    if not isinstance(parsed, dict):
        raise ValueError("The model response was not a JSON object.")
    return cast("dict[str, object]", parsed)


def parse_chat_completion_json(response_data: dict[str, Any]) -> dict[str, object]:
    """Extract summary JSON from an OpenAI-compatible chat-completions response.

    Args:
        response_data: Decoded chat-completions response.

    Returns:
        The parsed summary JSON object.

    Raises:
        ValueError: If the response has no message content or the content is empty.
    """
    try:
        output_text = response_data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("The chat-completions response did not include message content.") from exc
    if not isinstance(output_text, str) or not output_text.strip():
        raise ValueError("The chat-completions response content was empty.")
    return parse_summary_json(output_text)


def summarize_from_parsed_json(
    parsed: dict[str, object],
    column: str,
    answers: list[TextAnswer],
) -> ColumnSummary:
    """Convert parsed model JSON into a ColumnSummary.

    Args:
        parsed: JSON object returned by the model.
        column: Column heading that was summarized.
        answers: Answers that were sent to the model.

    Returns:
        The summary, with the number of answers filled in.
    """
    return ColumnSummary(
        column=column,
        response_count=len(answers),
        summary=str(parsed["summary"]),
        recurring_themes=list(cast("list[str]", parsed["recurring_themes"])),
        notable_minority_views=list(cast("list[str]", parsed["notable_minority_views"])),
        suggested_follow_up_questions=list(
            cast("list[str]", parsed["suggested_follow_up_questions"])
        ),
        product_implications=list(cast("list[str]", parsed["product_implications"])),
        representative_response_ids=list(cast("list[int]", parsed["representative_response_ids"])),
        caveats=list(cast("list[str]", parsed["caveats"])),
    )


def summarize_with_litellm(
    client: ChatCompletionsClient,
    column: str,
    answers: list[TextAnswer],
    *,
    api_key: str,
    base_url: str,
    model: str,
    user_agent: str,
    max_tokens: int,
    reasoning_effort: str | None,
) -> ColumnSummary:
    """Send redacted answers to a LiteLLM chat-completions endpoint.

    Args:
        client: HTTP client used to post the request.
        column: Column heading being summarized.
        answers: Answers to summarize.
        api_key: LiteLLM API key.
        base_url: LiteLLM base URL without the /chat/completions suffix.
        model: Model name.
        user_agent: User-Agent header value.
        max_tokens: Most tokens the model may return.
        reasoning_effort: Optional reasoning effort to pass through.

    Returns:
        The structured summary.

    Raises:
        ValueError: If there are no answers or the response is not a JSON object.
    """
    if not answers:
        raise ValueError(f"No non-empty answers found for column: {column}")

    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": user_agent,
    }
    response = client.post(
        url,
        headers=headers,
        json=build_chat_payload(column, answers, model, max_tokens, reasoning_effort),
    )
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise ValueError("The LiteLLM response was not a JSON object.")
    parsed = parse_chat_completion_json(data)
    return summarize_from_parsed_json(parsed, column, answers)


def write_summary_files(
    summary: ColumnSummary,
    model: str,
    answers: list[TextAnswer],
    reasoning_effort: str | None = None,
    output_dir: Path = LLM_SUMMARY_DIR,
) -> tuple[Path, Path]:
    """Write Markdown and JSON summary artifacts.

    Args:
        summary: Summary to write.
        model: Model name to record.
        answers: Answers that were summarized.
        reasoning_effort: Reasoning effort to record and add to the file names.
        output_dir: Folder to write into.

    Returns:
        The Markdown file path and the JSON file path.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(summary.column)
    suffix = f".{slugify(reasoning_effort)}" if reasoning_effort else ""
    markdown_path = output_dir / f"{slug}{suffix}.md"
    json_path = output_dir / f"{slug}{suffix}.json"
    generated_at = datetime.now(UTC).isoformat()

    json_payload = {
        "generated_at": generated_at,
        "model": model,
        "reasoning_effort": reasoning_effort,
        "source_column": summary.column,
        "answers": [asdict(answer) for answer in answers],
        "summary": asdict(summary),
    }
    json_path.write_text(json.dumps(json_payload, indent=2) + "\n", encoding="utf-8")

    markdown_path.write_text(
        "\n\n".join([
            f"# LLM Summary: {summary.column}",
            (
                f"Generated: {generated_at}\n\nModel: `{model}`"
                + (f"\n\nReasoning effort: `{reasoning_effort}`" if reasoning_effort else "")
            ),
            f"Non-empty answers summarized: {summary.response_count}",
            "## Summary\n\n" + summary.summary,
            "## Recurring Themes\n\n" + bullet_list(summary.recurring_themes),
            "## Notable Minority Views\n\n" + bullet_list(summary.notable_minority_views),
            "## Product Implications\n\n" + bullet_list(summary.product_implications),
            (
                "## Suggested Follow-Up Questions\n\n"
                + bullet_list(summary.suggested_follow_up_questions)
            ),
            (
                "## Representative Response IDs\n\n"
                + ", ".join(str(item) for item in summary.representative_response_ids)
            ),
            "## Caveats\n\n" + bullet_list(summary.caveats),
        ])
        + "\n",
        encoding="utf-8",
    )
    return markdown_path, json_path


def write_prompt_file(column: str, answers: list[TextAnswer]) -> Path:
    """Write the exact prompt that would be sent for one column.

    Args:
        column: Column heading being summarized.
        answers: Answers to include in the prompt.

    Returns:
        The path of the prompt file.
    """
    LLM_SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    prompt_path = LLM_SUMMARY_DIR / f"{slugify(column)}.prompt.txt"
    prompt_path.write_text(build_prompt(column, answers), encoding="utf-8")
    return prompt_path


def bullet_list(items: list[str]) -> str:
    """Render Markdown bullets.

    Args:
        items: Text for each bullet.

    Returns:
        One bullet per line, or a single "None" bullet when empty.
    """
    return "\n".join(f"- {item}" for item in items) if items else "- None"


def list_columns(source_path: Path = RAW_RESPONSES_CSV) -> list[str]:
    """Return source CSV columns."""
    rows = read_responses(source_path)
    return list(rows[0]) if rows else []


def loose_text_columns(source_path: Path = RAW_RESPONSES_CSV) -> list[str]:
    """Return known free-text columns present in the source data."""
    available = set(list_columns(source_path))
    return [column for column in FREE_TEXT_COLUMNS if column in available]


def load_env_file(path: Path) -> None:
    """Load simple KEY=VALUE pairs into the environment without overriding existing values."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = value


def certificate_verify_path() -> str | bool:
    """Return an explicit CA bundle path for httpx when configured."""
    return os.getenv("SSL_CERT_FILE") or os.getenv("REQUESTS_CA_BUNDLE") or True


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments.

    Returns:
        The parsed command-line options.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--column", help="Exact survey column heading to summarize.")
    parser.add_argument(
        "--all-free-text",
        action="store_true",
        help="Summarize every known free-text survey column.",
    )
    parser.add_argument("--model", default=None)
    parser.add_argument(
        "--base-url",
        default=None,
        help="LiteLLM base URL without the /chat/completions suffix.",
    )
    parser.add_argument(
        "--user-agent",
        default=None,
    )
    parser.add_argument("--max-tokens", type=int, default=1200)
    parser.add_argument("--timeout", type=float, default=60.0, help="HTTP timeout in seconds.")
    parser.add_argument(
        "--reasoning-effort",
        default=None,
        choices=["none", "minimal", "low", "medium", "high", "xhigh"],
        help="Optional LiteLLM/OpenAI reasoning effort pass-through.",
    )
    parser.add_argument("--limit", type=int, help="Summarize only the first N non-empty answers.")
    parser.add_argument("--list-columns", action="store_true")
    parser.add_argument(
        "--env-file",
        type=Path,
        default=Path(".env"),
        help="Environment file to load before reading LiteLLM settings.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Write the prompt without calling the API.",
    )
    return parser.parse_args()


def resolve_columns(args: argparse.Namespace) -> list[str]:
    """Resolve CLI column selection.

    Args:
        args: Parsed command-line options.

    Returns:
        The columns to summarize.

    Raises:
        SystemExit: If neither --column nor --all-free-text was passed.
    """
    if args.all_free_text:
        return loose_text_columns()
    if args.column:
        return [str(args.column)]
    raise SystemExit("Pass --column, --all-free-text, or --list-columns.")


def main() -> None:
    """Run the column summarization workflow.

    Raises:
        SystemExit: If the API key is missing, the LLM extra is not installed,
            or any column fails.
    """
    args = parse_args()
    load_env_file(args.env_file)
    model = args.model or os.getenv("LITELLM_MODEL", DEFAULT_LITELLM_MODEL)
    base_url = args.base_url or os.getenv("LITELLM_BASE_URL", DEFAULT_LITELLM_BASE_URL)
    user_agent = args.user_agent or os.getenv("LITELLM_USER_AGENT", DEFAULT_USER_AGENT)
    reasoning_effort = args.reasoning_effort or os.getenv("LITELLM_REASONING_EFFORT")

    if args.list_columns:
        for column in list_columns():
            if column != CONTACT_COLUMN:
                print(column)
        return
    columns = resolve_columns(args)

    if args.dry_run:
        for column in columns:
            answers = collect_answers(column, limit=args.limit)
            print(f"Wrote {write_prompt_file(column, answers)}")
        return

    api_key = os.getenv("LITELLM_API_KEY")
    if not api_key:
        raise SystemExit("Set LITELLM_API_KEY before calling the LiteLLM API.")

    try:
        import httpx
    except ImportError as exc:
        raise SystemExit(
            "Install the LLM extra before calling the API: python -m pip install -e '.[llm]'"
        ) from exc

    failures: list[str] = []
    with httpx.Client(timeout=args.timeout, verify=certificate_verify_path()) as client:
        for column in columns:
            answers = collect_answers(column, limit=args.limit)
            try:
                summary = summarize_with_litellm(
                    cast("ChatCompletionsClient", client),
                    column,
                    answers,
                    api_key=api_key,
                    base_url=base_url,
                    model=model,
                    user_agent=user_agent,
                    max_tokens=args.max_tokens,
                    reasoning_effort=reasoning_effort,
                )
            except Exception as exc:  # noqa: BLE001  # one failed column must not stop the rest
                failures.append(f"{column}: {exc}")
                print(f"Failed {column}: {exc}")
                continue
            markdown_path, json_path = write_summary_files(
                summary,
                model,
                answers,
                reasoning_effort,
            )
            print(f"Wrote {markdown_path}")
            print(f"Wrote {json_path}")
    if failures:
        raise SystemExit("One or more LiteLLM requests failed:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
