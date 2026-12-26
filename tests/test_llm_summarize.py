from __future__ import annotations

import argparse
import csv
import json
import os
from typing import TYPE_CHECKING, Any

import pytest

from amsat_survey.analyze import CONTACT_COLUMN
from amsat_survey.llm_summarize import (
    ChatCompletionsClient,
    ColumnSummary,
    TextAnswer,
    build_chat_payload,
    certificate_verify_path,
    collect_answers,
    load_env_file,
    loose_text_columns,
    parse_chat_completion_json,
    resolve_columns,
    slugify,
    summarize_with_litellm,
    write_summary_files,
)

if TYPE_CHECKING:
    from pathlib import Path


def write_source_csv(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Timestamp", "Loose text", CONTACT_COLUMN])
        writer.writerow(["2026-05-01", "Please email jane@example.com about filters.", "Jane"])
        writer.writerow(["2026-05-02", "", "No"])
        writer.writerow(["2026-05-03", "Keep it simple.", ""])


def test_collect_answers_redacts_email_addresses(tmp_path: Path) -> None:
    source = tmp_path / "responses.csv"
    write_source_csv(source)

    answers = collect_answers("Loose text", source_path=source)

    assert [answer.response_id for answer in answers] == [1, 3]
    assert answers[0].text == "Please email [email redacted] about filters."


def test_collect_answers_refuses_contact_column(tmp_path: Path) -> None:
    source = tmp_path / "responses.csv"
    write_source_csv(source)

    with pytest.raises(ValueError, match="contact-details"):
        collect_answers(CONTACT_COLUMN, source_path=source)


SUMMARY_JSON = {
    "summary": "Respondents want filtering but some prefer simplicity.",
    "recurring_themes": ["Filtering", "Simplicity"],
    "notable_minority_views": ["Avoid adding clutter."],
    "suggested_follow_up_questions": ["Which filters matter most?"],
    "product_implications": ["Prototype filters without changing defaults."],
    "representative_response_ids": [1, 3],
    "caveats": ["Small sample."],
}


class FakeHttpResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, object]:
        return {"choices": [{"message": {"content": json.dumps(SUMMARY_JSON)}}]}


class FakeChatClient:
    def __init__(self) -> None:
        self.url: str | None = None
        self.kwargs: dict[str, Any] | None = None

    def post(
        self,
        url: str,
        *,
        headers: dict[str, str],
        json: dict[str, object],
    ) -> FakeHttpResponse:
        self.url = url
        self.kwargs = {"headers": headers, "json": json}
        return FakeHttpResponse()


def test_build_chat_payload_uses_json_schema_response_format() -> None:
    payload = build_chat_payload(
        "Loose text",
        [TextAnswer(1, "Filter by mode.")],
        "test-model",
        200,
        "xhigh",
    )

    assert payload["model"] == "test-model"
    assert payload["max_tokens"] == 200
    assert payload["reasoning_effort"] == "xhigh"
    assert payload["response_format"] == {
        "type": "json_schema",
        "json_schema": {
            "name": "column_summary",
            "strict": True,
            "schema": payload["response_format"]["json_schema"]["schema"],  # type: ignore[index]
        },
    }


def test_parse_chat_completion_json_reads_message_content() -> None:
    parsed = parse_chat_completion_json({
        "choices": [{"message": {"content": json.dumps(SUMMARY_JSON)}}]
    })

    assert parsed["summary"] == SUMMARY_JSON["summary"]


def test_summarize_with_litellm_posts_to_chat_completions() -> None:
    client = FakeChatClient()
    summary = summarize_with_litellm(
        client,
        "Loose text",
        [
            TextAnswer(1, "Filter by mode."),
            TextAnswer(3, "Keep it simple."),
        ],
        api_key="secret",  # pragma: allowlist secret
        base_url="https://litellm.example.test",
        model="test-model",
        user_agent="test-agent",
        max_tokens=200,
        reasoning_effort="xhigh",
    )

    assert isinstance(summary, ColumnSummary)
    assert summary.recurring_themes == ["Filtering", "Simplicity"]
    assert isinstance(client, ChatCompletionsClient)
    assert client.url == "https://litellm.example.test/chat/completions"
    assert client.kwargs is not None
    assert client.kwargs["headers"]["Authorization"] == "Bearer secret"
    assert client.kwargs["headers"]["User-Agent"] == "test-agent"
    assert client.kwargs["json"]["model"] == "test-model"
    assert client.kwargs["json"]["reasoning_effort"] == "xhigh"


def test_write_summary_files(tmp_path: Path) -> None:
    summary = ColumnSummary(
        column="Loose text?",
        response_count=2,
        summary="Short summary.",
        recurring_themes=["Theme"],
        notable_minority_views=[],
        suggested_follow_up_questions=["Question?"],
        product_implications=["Implication"],
        representative_response_ids=[1],
        caveats=["Caveat"],
    )

    markdown_path, json_path = write_summary_files(
        summary,
        "test-model",
        [TextAnswer(1, "Answer")],
        reasoning_effort="xhigh",
        output_dir=tmp_path,
    )

    assert markdown_path == tmp_path / "loose-text.xhigh.md"
    assert json_path == tmp_path / "loose-text.xhigh.json"
    assert "Short summary." in markdown_path.read_text(encoding="utf-8")
    assert json.loads(json_path.read_text(encoding="utf-8"))["model"] == "test-model"


def test_slugify_has_fallback() -> None:
    assert slugify("???") == "column"


def test_load_env_file_sets_missing_values(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join([  # noqa: FLY002  # list keeps the allowlist-pragma comment on its line
            "# comment",
            "LITELLM_API_KEY='secret'",  # pragma: allowlist secret
            'LITELLM_MODEL="model-from-file"',
        ]),
        encoding="utf-8",
    )
    monkeypatch.delenv("LITELLM_API_KEY", raising=False)
    monkeypatch.setenv("LITELLM_MODEL", "model-from-env")

    load_env_file(env_file)

    assert os.environ["LITELLM_API_KEY"] == "secret"  # pragma: allowlist secret
    assert os.environ["LITELLM_MODEL"] == "model-from-env"


def test_certificate_verify_path_prefers_ssl_cert_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SSL_CERT_FILE", "/tmp/certs.pem")
    monkeypatch.setenv("REQUESTS_CA_BUNDLE", "/tmp/requests.pem")

    assert certificate_verify_path() == "/tmp/certs.pem"


def test_loose_text_columns_returns_known_free_text_columns(tmp_path: Path) -> None:
    source = tmp_path / "responses.csv"
    with source.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "Timestamp",
            "What do you primarily use this page for?",
            "On which device do you usually access this page?",
            "Can you think of data we should be collecting that we are not?",
        ])
        writer.writerow(["2026-05-01", "Checking status", "Desktop", "More history"])

    assert loose_text_columns(source) == [
        "What do you primarily use this page for?",
        "Can you think of data we should be collecting that we are not?",
    ]


def test_resolve_columns_prefers_all_free_text(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "amsat_survey.llm_summarize.loose_text_columns",
        lambda: ["First", "Second"],
    )
    namespace = argparse.Namespace(all_free_text=True, column="Ignored")

    assert resolve_columns(namespace) == ["First", "Second"]
