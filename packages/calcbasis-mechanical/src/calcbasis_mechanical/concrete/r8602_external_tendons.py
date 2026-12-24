"""mechanical/R-8602 — Beam strengthened with external tendons (GB 50367)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._strengthen import (
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    gb50367,
    old_limit,
    old_strength,
    root,
)

CALC_ID = "mechanical/R-8602"


def _formula(v, ctx):
    b, h, h0, fc = v["width"], v["depth"], v["effective_depth"], v["old_concrete_strength"]
    if h0 >= h or v["top_bar_edge"] >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below depth, and top_bar_edge below effective_depth.",
            hint="Measure both from the compression face.",
        )
    place = h if v["tendon_depth"] is None else v["tendon_depth"]
    if place < h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tendons lie above the old bars.",
            hint="tendon_depth is the distance from the compression face to the tendons.",
        )
    pull, push, top = v["old_steel_strength"] * v["bars"], v["old_steel_strength"] * v["top_bars"], v["top_bar_edge"]
    limit = old_limit(v["old_steel_strength"])
    most = 0.85 * limit * h0
    before = old_strength(b, h0, top, fc, pull, push, limit)
    stress, target = v["tendon_stress"], v["moment"] * 1e6

    def bending(x, push):
        return fc * b * x * (place - x / 2.0) + push * (place - top) - pull * (place - h0)

    if target > bending(most, push):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete is too weak for this moment. The limit is {bending(most, push) / 1e6:.4g} kN·m.",
            hint="Make the section larger first (R-8501).",
        )
    needed = 0.0
    x = 0.0
    if target > before:
        for force in (push, 0.0):
            x = root(lambda x, force=force: bending(x, force) - target, 0.0, h)
            needed = max((fc * b * x - pull + force) / stress, 0.0)
            if force == 0.0 or x >= 2.0 * top:
                break
        if x > most:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stress block gets deeper than allowed.",
                hint="Make the section larger first (R-8501).",
            )
    result = {
        "needed_area": needed,
        "old_strength": before / 1e6,
        "block_depth": x,
        "largest_depth": most,
        "limit_strength": bending(most, push) / 1e6,
    }
    if target <= before:
        del result["block_depth"]
        ctx.warn("strong_enough", "The old beam carries this moment without tendons.")
    area = v["tendon_area"]
    if area is not None:
        deep = (stress * area + pull - push) / (fc * b)
        used = push
        if push > 0.0 and deep < 2.0 * top:
            used, deep = 0.0, (stress * area + pull) / (fc * b)
        if deep > most:
            deep = most
            ctx.warn(
                "much_steel", "The stress block would be deeper than allowed. The strength is taken at the limit depth."
            )
        strength = bending(deep, used)
        result.update({"strength": strength / 1e6, "utilization": 100.0 * target / strength})
        if target > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The tendons are not enough for this moment.")
        if v["end_angle"] > 0.0:
            result["shear_gain"] = 0.8 * stress * area * math.sin(math.radians(v["end_angle"])) / 1e3
    if v["kind"] == "ties":
        if v["tie_strength"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: ties need tie_strength.", hint="Give the design strength of the bars."
            )
        result["first_guess"] = max(target - before, 0.0) / (v["tie_strength"] * 0.8 * place)
        if area is not None:
            whole = stress + 1e3 * v["force_growth"] / area
            result.update({"tie_stress": whole, "tie_utilization": 100.0 * whole / (0.8 * v["tie_strength"])})
            if whole >= 0.8 * v["tie_strength"]:
                ctx.warn(
                    "tie_overloaded",
                    "The tie gets more than 0.8 of its design strength. Lower the prestress or take more steel.",
                )
        if v["middle_length"] is not None:
            result["side_pull"] = 500.0 * v["middle_length"] * math.sqrt(2.0 * stress / 2.0e5)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with external tendons (GB 50367)",
        version="1.0.0",
        summary="Area of external strands or steel ties that a rectangular concrete beam needs in bending, the strength with a given area, the gain in shear and the sideways pull that tensions the ties, to GB 50367.",
        keywords=(
            "strengthening",
            "external prestressing",
            "unbonded strands",
            "steel ties",
            "beam",
            "体外预应力加固",
            "下撑式拉杆",
            "无粘结钢绞线",
            "横向张拉",
            "受弯加固",
            "GB 50367",
        ),
        inputs=(
            Param(
                "kind",
                "strand: unbonded prestressing strand. ties: ordinary steel bars below the beam.",
                kind="choice",
                choices=("strand", "ties"),
            ),
            positive("moment", "Design moment after the work, with that of the loads before.", "kN*m", "M"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("depth", "Depth of the beam.", "mm", "h"),
            positive("effective_depth", "Depth from the compression face to the old bars.", "mm", "h_0"),
            OLD_CONCRETE,
            positive("bars", "Old tension bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            zero("top_bars", "Old compression bars.", "mm**2", "A_s2", "left out"),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "tendon_stress",
                "Stress of the tendons when tensioned. It counts as the stress at failure.",
                "MPa",
                "σ_p",
            ),
            positive(
                "tendon_depth",
                "Distance from the compression face to the tendons. Left out: the depth of the beam.",
                "mm",
                "h_p",
                False,
            ),
            positive("tendon_area", "Tendons chosen, for the check.", "mm**2", "A_p", False),
            zero("end_angle", "Slope of the tendons near the supports.", "deg", "α", "straight tendons"),
            positive("tie_strength", "Design strength of ordinary ties.", "MPa", "f_py", False),
            zero(
                "force_growth", "Growth of the force in the ties from loads after the work.", "kN", "ΔN", "no new load"
            ),
            positive(
                "middle_length",
                "Length of the level middle part of the ties, for tensioning by pulling them together.",
                "m",
                "L_2",
                False,
            ),
        ),
        outputs=(
            Output("needed_area", "Tendons that the moment needs.", "mm**2", "A_pn"),
            Output("utilization", "Moment against the strength with the chosen tendons.", "percent", "η"),
            Output("strength", "Bending strength with the chosen tendons.", "kN*m", "M_u"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("limit_strength", "Largest moment this method can reach.", "kN*m", "M_max"),
            Output("block_depth", "Depth of the stress block with the needed tendons.", "mm", "x"),
            Output("largest_depth", "Largest depth allowed.", "mm", "x_b"),
            Output("shear_gain", "Shear strength that sloping tendons add.", "kN", "V_bp"),
            Output("first_guess", "First guess of the ties from the added moment.", "mm**2", "A_g"),
            Output("tie_stress", "Stress in the ties under all loads.", "MPa", "σ_t"),
            Output("tie_utilization", "Stress against 0.8 of the design strength.", "percent", "η_t"),
            Output("side_pull", "Largest sideways pull of each tie in the middle.", "mm", "ΔH"),
        ),
        formulas=(
            "M = f_c0·b·x·(h_p − x/2) + f_y0·A_s2·(h_p − a_2) − f_y0·A_s0·(h_p − h_0)",
            "A_pn = (f_c0·b·x − f_y0·A_s0 + f_y0·A_s2)/σ_p",
            "2·a_2 ≤ x ≤ x_b = 0.85·ξ_b·h_0, M_max at x = x_b",
            "V_bp = 0.8·σ_p·A_p·sin(α)",
            "A_g = (M − M_u0)/(0.8·f_py·h_p)",
            "σ_t = σ_p + ΔN/A_p < 0.8·f_py",
            "ΔH ≤ L_2/2·√(2·σ_p/E_s)",
        ),
        assumptions=(
            "The stress of the tendons at failure equals the one at tensioning: growth and losses even out (7.2.1).",
            "The push of the tendons along the beam is left out, which is safe.",
            "If the stress block is flatter than 2·a_2, the compression bars are not counted.",
            "The ties have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "Strands may be tensioned to 0.70 of their strength in the calculation, 0.75 at the jack if friction is large (7.2.1).",
            "The section is a rectangle, and the old concrete goes up to C50.",
            "Losses, anchorages, the local pressure at the bends and fire protection of the tendons are separate checks.",
            "The shear strength with the tendons is that of the old beam plus V_bp.",
        ),
        sources=(
            gb50367(
                "7.2.1 to 7.2.4, 7.3.1, 7.3.2", "Bending and shear with external tendons, ties and their tensioning."
            ),
        ),
        related=(
            "mechanical/R-8501",
            "mechanical/R-8601",
            "mechanical/R-7102",
        ),
        formula=_formula,
    )
)
