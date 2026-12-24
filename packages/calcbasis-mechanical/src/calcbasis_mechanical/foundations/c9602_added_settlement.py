"""mechanical/C-9602 — Settlement of an old building after more load (JGJ 123)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj123, not_negative, positive
from ._ground import by_layers, corner, experience_factor, step

CALC_ID = "mechanical/C-9602"
SCOPE = "Follows JGJ 123-2012. GB 55021-2021 and GB 55003-2021 override it where they differ."


def _formula(v, ctx):
    b, length = v["width"], v["length"]
    area = b * length
    extra = v["added_load"] / area
    s = by_layers(
        lambda z: 4.0 * corner(b / 2.0, length / 2.0, z), v["layers"], min(b, length) / 2.0, step(min(b, length))
    )
    psi = v["settlement_factor"]
    if psi is None:
        psi = experience_factor(s["modulus"], 1.0)
    new = psi * extra * s["settlement"]
    if s["share"] > 2.5 * (1.0 + 1e-9) and not v["rock_below"] == "yes":
        ctx.warn(
            "layers_too_shallow",
            f"The lowest slice still gives {s['share']:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    past, later, degree = v["past_settlement"], v["remaining_settlement"], v["consolidation_degree"]
    if later is not None and degree is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: remaining_settlement and consolidation_degree say the same thing twice.",
            hint="Give one of them, or none when the building has come to rest.",
        )
    if later is None:
        later = 0.0
        if degree is not None:
            if degree <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: consolidation_degree must be above zero.",
                    hint="It is the settlement so far over the final one.",
                )
            later = past * (100.0 - degree) / degree
    result = {
        "final_settlement": past + new + later,
        "added_settlement": new,
        "remaining_settlement_used": later,
        "future_settlement": new + later,
        "added_pressure": extra,
        "used_factor": psi,
        "mean_modulus": s["modulus"],
        "calculation_depth": s["depth"],
    }
    limit = v["allowed_future_settlement"]
    if limit is not None:
        result["utilization"] = 100.0 * (new + later) / limit
        if new + later > limit * (1.0 + 1e-9):
            ctx.warn("settles_too_much", f"The building settles {new + later:.4g} mm more; allowed are {limit:.4g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of an old building after more load (JGJ 123)",
        version="1.0.0",
        summary="Final settlement of an existing footing after a storey is added or the base is made larger: the part that has happened, the part that is still to come from the old load, and the part from the added load by layers, to JGJ 123-2012, 5.3.",
        keywords=(
            "老房子加层还会沉多少",
            "房子加层以后沉降",
            "added storey settle",
            "existing building",
            "added storey",
            "settlement",
            "added load",
            "enlarged footing",
            "strengthening",
            "degree of consolidation",
            "既有建筑",
            "加层",
            "增加荷载",
            "附加沉降",
            "地基变形",
            "加大基础",
            "沉降未稳定",
            "JGJ 123",
        ),
        inputs=(
            positive("added_load", "Load that is added, quasi-permanent combination.", "kN", "ΔF"),
            positive("length", "Length of the base after the change.", "m", "l"),
            positive("width", "Width of the base after the change.", "m", "b"),
            Param(
                "layers",
                "Soil layers from the base down.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    Param("thickness", "Thickness.", unit="m", symbol="h_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "modulus",
                        "Modulus of the layer. Same base: deformation modulus from a load test on the old soil (Annex B). Larger base: compression modulus of the old soil. Treated soil: modulus after the treatment.",
                        unit="MPa",
                        symbol="E_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            not_negative("past_settlement", "Settlement so far, from measurements or records.", "mm", "s_0"),
            not_negative("remaining_settlement", "Settlement still to come from the old load.", "mm", "s_r", False),
            Param(
                "consolidation_degree",
                "Settlement so far over the final one under the old load, in place of remaining_settlement.",
                unit="percent",
                symbol="U",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive(
                "settlement_factor",
                "Factor from local records. Without it Table 5.3.5 of GB 50007 counts, with the column for heavy load, on the safe side.",
                "1",
                "ψ_g",
                False,
            ),
            Param(
                "rock_below",
                "Is there rock below the last layer?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="without rock the calculation checks the depth",
            ),
            positive("allowed_future_settlement", "Allowed settlement from now on.", "mm", "s_a", False),
        ),
        outputs=(
            Output("final_settlement", "Settlement from the first day to the end.", "mm", "s"),
            Output("added_settlement", "Settlement from the added load.", "mm", "s_1"),
            Output("remaining_settlement_used", "Settlement still to come from the old load.", "mm", "s_2"),
            Output("future_settlement", "Settlement from now on.", "mm", "s_f"),
            Output("utilization", "Settlement from now on over the allowed one.", "percent", "η"),
            Output("added_pressure", "Added pressure on the soil.", "kPa", "Δp"),
            Output("used_factor", "Factor in the calculation.", "1", "ψ_s"),
            Output("mean_modulus", "Mean modulus of the layers.", "MPa", "E_m"),
            Output("calculation_depth", "Depth of the layers.", "m", "z_n"),
        ),
        formulas=(
            "s = s_0 + s_1 + s_2",
            "Δp = ΔF/(l·b)",
            "s_1 = ψ_s·Δp·Σ (z_i·ᾱ_i − z_(i−1)·ᾱ_(i−1))/E_i",
            "s_2 = s_r, or s_2 = s_0·(1 − U)/U, or 0 for a building at rest",
            "s_f = s_1 + s_2, η = s_f/s_a",
        ),
        assumptions=(
            "The added load spreads evenly over the base as it is after the change.",
            "The stress in the soil is that of an elastic half space below the middle of the base.",
        ),
        limitations=(
            SCOPE,
            "Without remaining_settlement and consolidation_degree the building counts as at rest.",
            "The differences between the footings matter more than the settlement itself. Compare them with C-3301.",
            "Neighbouring footings with added load are not included (C-3002).",
            "Table 5.3.5 of GB 50007 was made for compression moduli. For a deformation modulus from a load test give settlement_factor.",
            "GB 55021-2021 replaces clause 5.3.1 on the allowed values.",
        ),
        sources=(
            jgj123("5.3.3 and 5.3.4", "Parts of the settlement and the modulus to use."),
            gb50007("5.3.5 to 5.3.7", "Settlement by layers and its factor."),
        ),
        related=(
            "mechanical/C-9601",
            "mechanical/C-3001",
            "mechanical/C-3301",
        ),
        formula=_formula,
    )
)
