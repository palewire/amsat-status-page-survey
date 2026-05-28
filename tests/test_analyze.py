from amsat_survey.analyze import redact_contact, themes_for_response


def test_redact_contact_detects_email() -> None:
    assert redact_contact("Jane Example jane@example.com") == "[contact provided]"


def test_redact_contact_keeps_empty_for_negative_answers() -> None:
    assert redact_contact("No") == ""
    assert redact_contact("") == ""


def test_themes_for_response_detects_filter_and_mobile() -> None:
    row = {
        "What do you primarily use this page for?": "Checking status",
        "What's the most frustrating thing about the current page, if anything?": (
            "Tapping reports on mobile is hard"
        ),
        "If we could make exactly one improvement, which would have the biggest impact for you?": (
            "Filter by FM or linear satellites"
        ),
        "Are there features from other satellite tools that you wish this site had?": "",
        "Can you think of data we should be collecting that we are not?": "",
    }

    themes = themes_for_response(row)

    assert "Filter by satellite type/mode" in themes
    assert "Mobile usability" in themes


def test_themes_for_response_uses_editable_codebook_terms() -> None:
    row = {
        "What do you primarily use this page for?": "",
        "What's the most frustrating thing about the current page, if anything?": "",
        "If we could make exactly one improvement, which would have the biggest impact for you?": (
            "More space between lines so each satellite is clear"
        ),
        "Are there features from other satellite tools that you wish this site had?": "",
        "Can you think of data we should be collecting that we are not?": "",
    }

    assert "Layout readability" in themes_for_response(row)
