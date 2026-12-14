"""Turn a problem report from an agent into a public issue (PRD section 11: correction channel).

This module only validates the report and writes the issue text. It never sends anything: the
hosted gateway files the issue, and a self-hosted server hands back a link for the user to submit.

Privacy (PRD section 12): the inputs of a calculation are part of the report only when the caller
states that the user agreed to share them. Free text from the caller is placed inside code blocks,
so it cannot mention people, embed images or inject markup into the public issue tracker.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import urlencode

from . import errors
from ._version import ENGINE_VERSION
from .errors import CalcError
from .registry import Registry, default_registry

ISSUE_REPOSITORY = "calcbasis/calcbasis"
ISSUE_LABEL = "agent-report"

CATEGORIES: dict[str, str] = {
    "wrong_result": "The numbers returned do not match a trusted reference.",
    "wrong_formula_or_source": "A formula, assumption or cited source is wrong or misquoted.",
    "applicability": "A case was accepted that should be refused, or refused that should be accepted.",
    "units": "A unit was misread, converted wrongly or rejected without reason.",
    "documentation": "The description, inputs, hints or warnings are unclear or misleading.",
    "missing_calculation": "A calculation that is needed does not exist.",
    "other": "Anything else.",
}

# Everything a caller may pass besides "summary".
FIELDS = frozenset(
    {
        "category",
        "calculation_id",
        "calculation_version",
        "result_hash",
        "details",
        "reported_value",
        "expected_value",
        "expected_basis",
        "inputs",
        "user_consented_to_share_inputs",
        "client",
        "channel",
    }
)

MAX_SUMMARY = 120
MAX_DETAILS = 4000
MAX_VALUE = 300
MAX_BASIS = 1500
MAX_CLIENT = 80
MAX_INPUTS_JSON = 6000
MAX_URL = 6000

_HASH = re.compile(r"sha256:[0-9a-f]{16,64}")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _text(value: Any, name: str, limit: int, required: bool = False) -> str:
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise CalcError(errors.INVALID_VALUE, f'"{name}" must be text.', hint=f'Pass "{name}" as a string.')
    cleaned = _CONTROL.sub("", value).replace("\r\n", "\n").strip()
    if required and not cleaned:
        raise CalcError(errors.MISSING_INPUT, f'"{name}" is required.', hint=f'Describe the problem in "{name}".')
    if len(cleaned) > limit:
        raise CalcError(
            errors.INVALID_VALUE,
            f'"{name}" is {len(cleaned)} characters long; the limit is {limit}.',
            hint=f'Shorten "{name}" to at most {limit} characters.',
        )
    return cleaned


def _fence(text: str, language: str = "text") -> str:
    """Wrap text in a code block whose fence is longer than any run of backticks inside it."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text}\n{fence}"


def _one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).replace("`", "'").strip()


def prepare(
    summary: str,
    category: str = "other",
    calculation_id: str | None = None,
    calculation_version: str | None = None,
    result_hash: str | None = None,
    details: str | None = None,
    reported_value: str | None = None,
    expected_value: str | None = None,
    expected_basis: str | None = None,
    inputs: Mapping[str, Any] | None = None,
    user_consented_to_share_inputs: bool = False,
    client: str | None = None,
    channel: str = "self-hosted",
    registry: Registry | None = None,
) -> dict[str, Any]:
    """Validate a report and return the issue title, body and a link that opens it pre-filled."""
    reg = registry or default_registry

    if category not in CATEGORIES:
        raise CalcError(
            errors.INVALID_VALUE,
            f'Unknown category "{category}".',
            hint="Pass one of: " + ", ".join(CATEGORIES) + ".",
        )
    summary = _one_line(_text(summary, "summary", MAX_SUMMARY, required=True))
    details = _text(details, "details", MAX_DETAILS)
    reported_value = _text(reported_value, "reported_value", MAX_VALUE)
    expected_value = _text(expected_value, "expected_value", MAX_VALUE)
    expected_basis = _text(expected_basis, "expected_basis", MAX_BASIS)
    client = _one_line(_text(client, "client", MAX_CLIENT))
    channel = _one_line(_text(channel, "channel", MAX_CLIENT)) or "unknown"

    if category == "wrong_result" and not (expected_value and expected_basis):
        raise CalcError(
            errors.MISSING_INPUT,
            'A "wrong_result" report needs "expected_value" and "expected_basis".',
            hint="State the value you expected and where it comes from (standard and clause, textbook and "
            "page, a hand calculation, or another tool), so that a maintainer can check it.",
        )

    calc = None
    if calculation_id:
        # Raises unknown_calculation / version_not_available with a hint, exactly as run_calculation does.
        calc = reg.get(calculation_id, calculation_version or None)
    elif category != "missing_calculation" and category != "other":
        raise CalcError(
            errors.MISSING_INPUT,
            f'A "{category}" report needs "calculation_id".',
            hint='Pass the id of the calculation the report is about, for example "mechanical/B-01".',
        )

    result_hash = _text(result_hash, "result_hash", 80)
    if result_hash and not _HASH.fullmatch(result_hash):
        raise CalcError(
            errors.INVALID_VALUE,
            '"result_hash" is not a CalcBasis result hash.',
            hint='Copy "result_hash" from the run_calculation result unchanged (it starts with "sha256:"), or omit it.',
        )

    inputs_json = ""
    inputs_shared = False
    if inputs and user_consented_to_share_inputs is True:
        inputs_json = json.dumps(inputs, ensure_ascii=False, indent=2, sort_keys=True, default=str)
        if len(inputs_json) > MAX_INPUTS_JSON:
            raise CalcError(
                errors.INVALID_VALUE,
                f'"inputs" is too large to attach ({len(inputs_json)} characters; the limit is {MAX_INPUTS_JSON}).',
                hint="Attach only the inputs needed to reproduce the problem.",
            )
        inputs_shared = True

    subject = calc.id if calc else "general"
    title = f"[{subject}] {summary}"

    # Same calculation, version, result and category -> same fingerprint, so repeats can be recognised.
    fingerprint = hashlib.sha256(
        "\n".join(
            [subject, calc.version if calc else "", result_hash, category, "" if result_hash else summary.lower()]
        ).encode("utf-8")
    ).hexdigest()[:16]

    rows = []
    if calc:
        rows.append(("Calculation", f"`{calc.id}` ({calc.name})"))
        rows.append(("Calculation version", f"`{calc.version}`"))
        rows.append(("Tier", calc.tier))
        rows.append(("Review status", calc.review_status))
    rows.append(("Category", f"`{category}`: {CATEGORIES[category]}"))
    if result_hash:
        rows.append(("result_hash", f"`{result_hash}`"))
    rows.append(("Engine version", f"`{ENGINE_VERSION}`"))
    rows.append(("Channel", f"`{channel}`"))
    if client:
        rows.append(("Reporting client", f"`{client}`"))

    parts = [
        f"<!-- calcbasis-agent-report fingerprint:{fingerprint} -->",
        "> Filed by an AI agent with the CalcBasis `report_issue` tool. The text in the grey boxes was written "
        "by the reporting agent and has not been checked by a maintainer.",
        "| | |\n|---|---|\n" + "\n".join(f"| {key} | {value} |" for key, value in rows),
        "### Summary\n\n" + _fence(summary),
    ]
    if details:
        parts.append("### Details\n\n" + _fence(details))
    if reported_value:
        parts.append("### Value returned by CalcBasis\n\n" + _fence(reported_value))
    if expected_value:
        parts.append("### Expected value\n\n" + _fence(expected_value))
    if expected_basis:
        parts.append("### Basis for the expected value\n\n" + _fence(expected_basis))
    if inputs_shared:
        parts.append(
            "### Inputs\n\nShared with the user's agreement, as stated by the reporting agent.\n\n"
            + _fence(inputs_json, "json")
        )
    else:
        parts.append(
            "### Inputs\n\nNot attached. Inputs are only published when the user agrees to share them. "
            "A maintainer may ask for a reproducing case in a comment."
        )
    body = "\n\n".join(parts) + "\n"

    new_issue = f"https://github.com/{ISSUE_REPOSITORY}/issues/new?"
    submit_url = new_issue + urlencode({"title": title, "body": body, "labels": ISSUE_LABEL})
    body_in_url = len(submit_url) <= MAX_URL
    if not body_in_url:  # GitHub refuses very long links: open the form with the title only
        submit_url = new_issue + urlencode({"title": title, "labels": ISSUE_LABEL})
    return {
        "status": "ok",
        "repository": ISSUE_REPOSITORY,
        "title": title,
        "body": body,
        "labels": [ISSUE_LABEL, f"category:{category}"],
        "fingerprint": fingerprint,
        "inputs_attached": inputs_shared,
        "submit_url": submit_url,
        "submit_url_includes_body": body_in_url,
    }
