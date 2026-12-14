"""Problem reports: validation, privacy of inputs, and safe issue text."""

import calcbasis_mechanical  # noqa: F401  (registers the calculations)
from calcbasis import api

HASH = "sha256:" + "ab" * 32


def _report(**fields):
    return api.dispatch("prepare_issue_report", fields)


def test_report_names_the_calculation_version_and_hash():
    out = _report(
        summary="Stress area of M12 looks low",
        category="wrong_result",
        calculation_id="mechanical/B-01",
        result_hash=HASH,
        reported_value="84.27 mm^2",
        expected_value="84.3 mm^2",
        expected_basis="ISO 898-1, nominal stress area of M12 coarse thread",
    )
    assert out["status"] == "ok"
    assert out["title"] == "[mechanical/B-01] Stress area of M12 looks low"
    assert "`mechanical/B-01`" in out["body"] and "`1.0.0`" in out["body"] and HASH in out["body"]
    assert out["labels"] == ["agent-report", "category:wrong_result"]
    assert out["submit_url"].startswith("https://github.com/calcbasis/calcbasis/issues/new?")


def test_inputs_are_left_out_unless_the_user_agreed():
    fields = dict(summary="Unclear hint", category="documentation", calculation_id="mechanical/B-01")
    secret = {"nominal_diameter": "12.3456 mm"}
    without = _report(**fields, inputs=secret)
    assert without["inputs_attached"] is False and "12.3456" not in without["body"]
    assert "12.3456" not in without["submit_url"]
    # Anything but an explicit true is not consent.
    assert _report(**fields, inputs=secret, user_consented_to_share_inputs="yes")["inputs_attached"] is False
    shared = _report(**fields, inputs=secret, user_consented_to_share_inputs=True)
    assert shared["inputs_attached"] is True and "12.3456" in shared["body"]


def test_free_text_cannot_escape_its_code_block():
    out = _report(
        summary="Check `this` @maintainer",
        category="documentation",
        calculation_id="mechanical/B-01",
        details="```\n@everyone ![x](http://example.invalid/x.png)\n````",
    )
    body = out["body"]
    assert "@maintainer" not in body.split("### Summary")[0]
    block = body.split("### Details\n\n")[1].split("\n\n### Inputs")[0]
    fence = block.split("text\n")[0]
    assert len(fence) == 5 and block.endswith(fence)  # longer than the longest run of backticks inside


def test_same_result_gives_the_same_fingerprint():
    fields = dict(category="units", calculation_id="mechanical/B-01", result_hash=HASH)
    assert (
        _report(summary="first wording", **fields)["fingerprint"] == _report(summary="other", **fields)["fingerprint"]
    )
    assert (
        _report(summary="first wording", **fields)["fingerprint"]
        != _report(summary="first wording", category="units", calculation_id="mechanical/B-01")["fingerprint"]
    )


def test_bad_reports_are_refused_with_a_hint():
    cases = [
        (dict(summary=""), "missing_input"),
        (dict(summary="x", category="nonsense"), "invalid_value"),
        (dict(summary="x", category="wrong_result", calculation_id="mechanical/B-01"), "missing_input"),
        (dict(summary="x", category="units"), "missing_input"),
        (dict(summary="x", calculation_id="mechanical/does-not-exist"), "unknown_calculation"),
        (dict(summary="x", calculation_id="mechanical/B-01", result_hash="abc"), "invalid_value"),
        (dict(summary="x" * 121), "invalid_value"),
        (dict(summary="x", surprise=1), "unknown_input"),
    ]
    for fields, code in cases:
        out = _report(**fields)
        assert out["status"] == "error" and out["error"]["code"] == code, fields
        assert out["error"].get("hint"), fields


def test_a_request_for_a_missing_calculation_needs_no_id():
    out = _report(summary="Need a gear tooth bending check", category="missing_calculation")
    assert out["status"] == "ok" and out["title"].startswith("[general] ")


def test_very_long_reports_get_a_link_without_the_body():
    out = _report(summary="Long", category="other", details="100 % " * 660)
    assert out["submit_url_includes_body"] is False and len(out["submit_url"]) < 300
