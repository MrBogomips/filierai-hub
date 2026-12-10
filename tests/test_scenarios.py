"""Scenario card front matter against its schema."""

from __future__ import annotations

from typing import Any

from filierai_hub.frontmatter import schema_errors

SCHEMA = "scenario-card.schema.json"


def _card(**extra: Any) -> dict[str, Any]:
    card: dict[str, Any] = {
        "id": "v9-sample-case",
        "variant": "sample-variant",
        "repository": "sample-repo",
        "status": "planned",
        "taxonomy": {"architecture.style": "monolith"},
        "plugins": ["eng-skills"],
        "wave": 1,
        "depends_on": [],
    }
    card.update(extra)
    return card


def test_card_without_stack_is_valid() -> None:
    assert schema_errors(_card(), SCHEMA) == []


def test_card_with_stack_is_valid() -> None:
    assert schema_errors(_card(stack=["java", "spring-boot"]), SCHEMA) == []


def test_stack_rejects_names_that_are_not_lowercase_slugs() -> None:
    assert schema_errors(_card(stack=[".NET"]), SCHEMA)


def test_stack_rejects_duplicates_and_empty_lists() -> None:
    assert schema_errors(_card(stack=["java", "java"]), SCHEMA)
    assert schema_errors(_card(stack=[]), SCHEMA)
