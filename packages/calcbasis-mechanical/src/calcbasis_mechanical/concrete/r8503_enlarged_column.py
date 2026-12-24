"""mechanical/R-8503 — Column strengthened with a new layer of reinforced concrete (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    above_c50,
    gb50010,
)
from ._strengthen import (
    CRUSH,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    STEEL_MODULUS,
    gb50367,
    root,
)

CALC_ID = "mechanical/R-8503"


def _formula(v, ctx):
    b, h, b0, hold = v["width"], v["depth"], v["old_width"], v["old_depth"]
    if b0 > b or hold > h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the old section must fit into the new one.",
            hint="width and depth are sizes after the work.",
        )
    if b0 * hold >= b * h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the new layer has no area.", hint="width and depth are sizes after the work."
        )
    edge, old_edge = v["bar_edge"], v["old_bar_edge"]
    if not edge < h / 2.0 or not old_edge < h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars of one side must lie in their half of the section.",
            hint="Measure bar_edge and old_bar_edge from the new face.",
        )
    force = v["axial_force"] * 1e3
    fc, fc0, fy0 = CONCRETE[v["concrete"]][0], v["old_concrete_strength"], v["old_steel_strength"]
    _, fy, modulus = STEEL[v["steel"]]
    new, old = v["new_bars"], v["old_bars"]
    slim = v["buckling_length"] * 1000.0 / min(b, h)
    factor = stability(slim)
    if factor is None:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the column is too slender, l0/b = {slim:.0f}.", hint="The table ends at 50."
        )
    squash = min(fy, 400.0)
    area = b0 * hold
    axial = 0.9 * factor * (fc0 * area + 2.0 * fy0 * old + 0.8 * (fc * (b * h - area) + 2.0 * squash * new))
    result = {"axial_strength": axial / 1e3, "axial_utilization": 100.0 * force / axial, "stability_factor": factor}
    if result["axial_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("axial_too_weak", "The column is too weak for the axial force alone.")
    if v["moment"] == 0.0:
        result["utilization"] = result["axial_utilization"]
        return result
    mixed = 0.5 * (fc0 + 0.9 * fc)
    stress = above_c50(v["concrete"], 1.0, 0.94) * mixed
    h0, h01 = h - edge, hold - (old_edge - (h - hold) / 2.0)
    if not 0.0 < h01 < hold:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the old bars must lie inside the old section.",
            hint="Measure old_bar_edge from the new face.",
        )

    def far(x):
        """Stress of the new and of the old bars on the far side, pull positive."""
        new_far = max(min((0.8 * h0 / x - 1.0) * modulus * CRUSH, fy), -squash)
        old_far = max(min((0.8 * h01 / x - 1.0) * STEEL_MODULUS * CRUSH, fy0), -fy0)
        return new_far, old_far

    def close(x):
        """Stress of the new and of the old bars on the near side, push positive."""
        strain = [CRUSH * (1.0 - 0.8 * place / x) for place in (edge, old_edge)]
        return (
            max(min(modulus * strain[0], 0.9 * squash), -fy),
            max(min(STEEL_MODULUS * strain[1], fy0), -fy0),
        )

    def axial_of(x):
        s, s0 = far(x)
        near, near0 = close(x)
        return stress * b * x + near * new + near0 * old - s * new - s0 * old

    if axial_of(h) < force:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above what the whole section can carry, {axial_of(h) / 1e3:.0f} kN.",
            hint="Make the new layer thicker or add bars.",
        )
    x = root(lambda x: axial_of(x) - force, 1e-6 * h, h)
    s, s0 = far(x)
    near, near0 = close(x)
    arm_moment = (
        stress * b * x * (h0 - x / 2.0)
        + near * new * (h0 - edge)
        + near0 * old * (h0 - old_edge)
        - s0 * old * (old_edge - edge)
    )
    extra = max(20.0, h / 30.0)
    raise_by = 1.0 if v["second_order"] == "no" else 1.2
    design = raise_by * v["moment"]
    eccentricity = design * 1e6 / force + extra + h / 2.0 - edge
    room = arm_moment - force * (h / 2.0 - edge + extra)
    use = 100.0 * force * eccentricity / arm_moment
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The column is still too weak for axial force and moment together.")
    result.update(
        {
            "utilization": max(use, result["axial_utilization"]),
            "bending_utilization": use,
            "moment_strength": room / 1e6,
            "design_moment": design,
            "eccentricity": eccentricity,
            "mixed_strength": mixed,
            "depth": x,
            "new_bar_stress": s,
            "old_bar_stress": s0,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column strengthened with a new layer of reinforced concrete (GB 50367)",
        version="1.0.0",
        summary="Axial strength and strength under axial force with bending of a rectangular column inside a new layer of concrete and bars, to GB 50367.",
        keywords=(
            "strengthening",
            "column jacketing",
            "section enlargement",
            "eccentric compression",
            "retrofit",
            "GB 50367",
            "增大截面加固",
            "柱加固",
            "轴心受压",
            "偏心受压",
            "外包混凝土",
        ),
        inputs=(
            positive("axial_force", "Design axial force after the work.", "kN", "N"),
            not_negative(
                "moment", "Design moment at the section that counts. 0 checks the axial force alone.", "kN*m", "M"
            ),
            Param(
                "second_order",
                "The moment includes second-order effects. GB 50367 then raises it by 1.2.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the usual design moment of a column",
            ),
            positive("width", "Width after the work.", "mm", "b"),
            positive("depth", "Depth in the direction of bending after the work.", "mm", "h"),
            positive("old_width", "Width of the old column.", "mm", "b_0"),
            positive("old_depth", "Depth of the old column.", "mm", "h_1"),
            positive("buckling_length", "Buckling length of the column.", "m", "l_0"),
            CONCRETE_GRADE,
            OLD_CONCRETE,
            positive("new_bars", "New bars of one side. The other side has the same.", "mm**2", "A_s"),
            Param(
                "steel",
                "Grade of the new bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="usual grade",
            ),
            positive("old_bars", "Old bars of one side. The other side has the same.", "mm**2", "A_s0"),
            OLD_STEEL,
            Param(
                "bar_edge",
                "Distance from the new face to the new bars.",
                unit="mm",
                symbol="a_s",
                default=45.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("old_bar_edge", "Distance from the new face to the old bars.", "mm", "a_s0"),
        ),
        outputs=(
            Output("utilization", "Larger of the checks.", "percent", "η"),
            Output("axial_strength", "Strength for the axial force alone.", "kN", "N_u"),
            Output("axial_utilization", "Check of the axial force alone.", "percent", "η_N"),
            Output("stability_factor", "Factor for slender columns.", "1", "φ"),
            Output("bending_utilization", "Check of axial force with moment.", "percent", "η_M"),
            Output("moment_strength", "Moment that the column can take with this axial force.", "kN*m", "M_u"),
            Output("design_moment", "Moment that counts.", "kN*m", "M_d"),
            Output("eccentricity", "Distance from the axial force to the far new bars.", "mm", "e"),
            Output("mixed_strength", "Strength of old and new concrete together.", "MPa", "f_cc"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("new_bar_stress", "Stress of the far new bars, pull positive.", "MPa", "σ_s"),
            Output("old_bar_stress", "Stress of the far old bars, pull positive.", "MPa", "σ_s0"),
        ),
        formulas=(
            "N_u = 0.9·φ·(f_c0·b_0·h_1 + 2·f_y0·A_s0 + 0.8·(f_c·(b·h − b_0·h_1) + 2·f_y·A_s))",
            "N = α_1·f_cc·b·x + σ_2·A_s + σ_20·A_s0 − σ_s·A_s − σ_s0·A_s0, f_cc = 0.5·(f_c0 + 0.9·f_c)",
            "N·e ≤ α_1·f_cc·b·x·(h_0 − x/2) + σ_2·A_s·(h_0 − a_s) + σ_20·A_s0·(h_0 − a_s0) − σ_s0·A_s0·(a_s0 − a_s), h_0 = h − a_s",
            "σ_s = (0.8·h_0/x − 1)·0.0033·E_s ≤ f_y, σ_s0 = (0.8·h_01/x − 1)·0.0033·E_s0 ≤ f_y0",
            "σ_2 = 0.0033·E_s·(1 − 0.8·a_s/x) ≤ 0.9·f_y, σ_20 = 0.0033·E_s0·(1 − 0.8·a_s0/x) ≤ f_y0",
            "e = M_d/N + e_a + h/2 − a_s, e_a = max(20 mm, h/30), M_d = 1.2·M with second-order effects",
            "h_01 = h_1 − a_s0 + (h − h_1)/2",
        ),
        assumptions=(
            "Old and new concrete act together. The faces are roughened and bonded (5.5.2).",
            "Bars at the sides along the depth are left out.",
            "The strength of new bars in compression counts up to 400 MPa.",
            "The near bars count with the stress that plane sections give. The code takes them at full strength, which needs a deep compression zone.",
            "The moment strength is found for the axial force that is given.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "Opposite sides get the same layer. For a layer on one side only, the code raises the moment by 1.3 and the bars lie differently.",
            "The factor 0.8 for the new layer holds without taking load off the column first.",
            "The commentary of 5.4.2 would keep a reserve of 10 % for new bars in tension, but the formula does not show it.",
            "The new layer must be at least 60 mm thick, 50 mm if sprayed (5.5.3).",
        ),
        sources=(
            gb50367("5.4.1 to 5.4.3", "Axial strength, strength with bending and eccentricity."),
            gb50010("6.2.5, 6.2.15", "Extra eccentricity and factor for slender columns."),
        ),
        related=(
            "mechanical/R-8501",
            "mechanical/R-4001",
            "mechanical/R-4002",
        ),
        formula=_formula,
    )
)
