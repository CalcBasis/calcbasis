"""mechanical/G-9610 — live load rating of an existing floor or roof by load test, AISC 360 Appendix 5.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9610"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_A5 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Appendix 5",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 5.2.6, 5.4.1 to 5.4.3",
    note="The tested strength of a floor or roof is the maximum applied test load plus the in-situ dead "
    "load. The live load rating is found by setting the tested strength equal to 1.2D + 1.6L, with L_r, "
    "S or R in place of L for roofs; more severe combinations are used where building codes require. "
    "While the maximum test load is held for one hour, the deformation shall not increase by more than "
    "10 % above that at the start of the holding period; the sequence may be repeated. Permanent set is "
    "recorded 24 hours after unloading. Before the test the engineer analyses the structure and writes "
    "a test plan. Unidentified bolts may be assumed ASTM A307 and rivets are taken as ASTM A502 Grade 1 "
    "unless shown otherwise (5.2.6). Applies to static vertical gravity loads only. Method cited; text "
    "not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in "
    "January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    tested = v["max_test_load"] + v["in_situ_dead_load"]
    dead = v["nominal_dead_load"] if v["nominal_dead_load"] is not None else v["in_situ_dead_load"]
    rating = (tested - 1.2 * dead) / 1.6
    if rating <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The test load does not exceed the factored dead load; no live load rating results.",
            hint="The tested strength must exceed 1.2D for a positive rating.",
        )
    out = {"tested_strength": tested, "live_load_rating": rating}
    if v["required_live_load"] is not None:
        out["rating_ratio"] = rating / v["required_live_load"]
        if rating < v["required_live_load"] * (1.0 - 1e-12):
            ctx.warn("rating_below_required", "The live load rating is below the required live load.")
    d0, d1 = v["deformation_start_of_hold"], v["deformation_end_of_hold"]
    if (d0 is None) != (d1 is None):
        raise CalcError(
            "missing_input",
            "The holding check needs the deformation at the start and at the end of the hold.",
            hint="Enter both deformations, or neither.",
        )
    if d0 is not None:
        if d1 < d0:
            raise CalcError(
                "invalid_value",
                "The deformation at the end of the hold is smaller than at its start.",
                hint="Check the readings; deformation under constant load should not decrease.",
            )
        increase = d1 / d0 - 1.0
        out["deformation_increase"] = increase
        out["hold_acceptable"] = 1.0 if increase <= 0.10 + 1e-12 else 0.0
        if increase > 0.10 + 1e-12:
            ctx.warn("creep_too_large", "Deformation grew by more than 10 % during the hold; repeat or reject.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Live load rating of an existing floor or roof by load test (AISC 360 Appendix 5)",
        version="1.1.0",
        summary=(
            "Tested strength (maximum test load plus in-situ dead load), the live load rating from 1.2D + 1.6L, "
            "and the 10 % limit on deformation growth during the one-hour hold, per AISC 360 Appendix 5.4."
        ),
        keywords=(
            "AISC Appendix 5 load test live load rating",
            "existing structure evaluation load test 1.2D + 1.6L",
            "load test hold one hour deformation 10 %",
            "既有钢结构 荷载试验 活荷载评定",
            "现有结构评估 静载试验 美标",
            "荷载试验 持荷 变形增长 10%",
        ),
        inputs=(
            Param("max_test_load", "Maximum applied test load.", unit="kPa", **_POS),
            Param("in_situ_dead_load", "In-situ dead load during the test.", unit="kPa", hard_min=0.0),
            Param(
                "nominal_dead_load",
                "Nominal dead load D for the rating (defaults to the in-situ dead load).",
                unit="kPa",
                symbol="D",
                required=False,
                hard_min=0.0,
            ),
            Param("required_live_load", "Live load the structure must carry.", unit="kPa", required=False, **_POS),
            Param(
                "deformation_start_of_hold",
                "Deformation at the start of the one-hour hold at maximum test load.",
                unit="mm",
                required=False,
                **_POS,
            ),
            Param(
                "deformation_end_of_hold",
                "Deformation at the end of the hold.",
                unit="mm",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("tested_strength", "Maximum test load plus in-situ dead load.", "kPa"),
            Output("live_load_rating", "Live load rating L = (tested − 1.2D)/1.6.", "kPa", "L"),
            Output("rating_ratio", "Rating divided by the required live load.", "1"),
            Output("deformation_increase", "Growth of deformation during the hold.", "1"),
            Output("hold_acceptable", "1 if the growth is at most 10 %, else 0.", "1"),
        ),
        formulas=(
            "tested strength = test load + in-situ dead load = 1.2D + 1.6L",
            "L = (tested strength − 1.2D)/1.6   (L_r, S or R for roofs)",
            "hold at maximum load 1 h: δ_end/δ_start − 1 ≤ 0.10",
        ),
        assumptions=(
            "Loads are uniform static gravity loads per unit area on the tested bay.",
            "The rating combination is 1.2D + 1.6L; use a more severe one where a building code requires it.",
        ),
        limitations=(
            "Seismic and moving loads are outside Appendix 5.",
            "The test plan, safety measures and permanent set after 24 hours are for the engineer of record.",
        ),
        sources=(AISC_A5,),
        related=("mechanical/G-1006",),
        formula=_formula,
    )
)
