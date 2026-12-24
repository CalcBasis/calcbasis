"""mechanical/R-8505 — Column strengthened with glued steel angles (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import positive, zero
from ._beam import (
    gb50010,
)
from ._strengthen import (
    CRUSH,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    STEEL_MODULUS,
    gb50367,
    root,
)

CALC_ID = "mechanical/R-8505"


def _formula(v, ctx):
    b, h, fc, fy, fa = v["width"], v["height"], v["old_concrete_strength"], v["old_steel_strength"], v["angle_strength"]
    if v["bar_edge"] >= h / 2.0 or v["angle_edge"] >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_edge and angle_edge must be below half the height.",
            hint="Measure both from the near face of the old column.",
        )
    slender = 1000.0 * v["buckling_length"] / min(b, h)
    factor = stability(slender)
    if factor is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness {slender:.3g} is above 50.",
            hint="Shorten the free length of the column.",
        )
    use_angle = 1.0 if v["seismic"] == "yes" else 0.9
    held = 1.1 if max(b, h) / min(b, h) <= 1.5 and max(b, h) <= 600.0 else 1.0
    bars, angles = v["bars"], v["angles"]
    central = 0.9 * factor * (held * fc * b * h + 2.0 * fy * bars + 2.0 * use_angle * fa * angles) / 1e3
    before = 0.9 * factor * (fc * b * h + 2.0 * fy * bars) / 1e3
    result = {
        "central_strength": central,
        "old_central_strength": before,
        "stability_factor": factor,
        "confinement_factor": held,
    }
    strength = central
    if v["moment"] > 0.0:
        h0, h01 = h - v["angle_edge"], h - v["bar_edge"]
        extra = 20.0 if h <= 600.0 else h / 30.0
        off = 1e3 * v["second_order_factor"] * v["moment"] / v["force"] + extra
        arm = off + h / 2.0 - v["angle_edge"]

        def stresses(x):
            bar = min(max((0.8 * h01 / x - 1.0) * STEEL_MODULUS * CRUSH, -fy), fy)
            angle = min(max((0.8 * h0 / x - 1.0) * v["angle_modulus"] * CRUSH, -fa), fa)
            return bar, angle

        def forces(x):
            bar, angle = stresses(x)
            block = fc * b * min(x, h)
            whole = block + fy * bars - bar * bars + use_angle * fa * angles - angle * angles
            turn = block * (h0 - min(x, h) / 2.0) + fy * bars * (h0 - v["bar_edge"])
            turn += use_angle * fa * angles * (h0 - v["angle_edge"]) - bar * bars * (v["bar_edge"] - v["angle_edge"])
            return whole, turn

        def balance(x):
            whole, turn = forces(x)
            return whole * arm - turn

        x = root(balance, 1e-4 * h, 1.5 * h)
        bent = forces(x)[0] / 1e3
        bar, angle = stresses(x)
        strength = min(central, bent)
        if x < 2.0 * v["bar_edge"]:
            ctx.warn(
                "flat_block",
                "The compressed zone is so flat that the bars in it may not yield. Check with R-4105 as well.",
            )
        result.update(
            {
                "eccentric_strength": bent,
                "eccentricity": off,
                "arm": arm,
                "block_depth": min(x, h),
                "bar_stress": bar,
                "angle_stress": angle,
            }
        )
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened column is still too weak. Take larger angles.")
    return {"utilization": 100.0 * v["force"] / strength, "strength": strength, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Column strengthened with glued steel angles (GB 50367)",
        version="1.0.0",
        summary="Strength of a concrete column with steel angles bonded to its corners and joined by battens, under a central force or under a force with a moment, to GB 50367.",
        keywords=(
            "strengthening",
            "steel jacketing",
            "steel angles",
            "battens",
            "column",
            "axial strength",
            "eccentric compression",
            "外粘型钢加固",
            "外包钢",
            "角钢",
            "缀板",
            "轴心受压",
            "偏心受压",
            "GB 50367",
        ),
        inputs=(
            positive("force", "Design axial force after the work.", "kN", "N"),
            zero(
                "moment",
                "Design moment. With slender columns enter C_m·η_ns·M_2 of GB/T 50010, 6.2.4.",
                "kN*m",
                "M",
                "central force",
            ),
            Param(
                "second_order_factor",
                "Factor on the moment: 1.2 for the same angles on both sides if second-order effects count, 1.0 if they do not.",
                unit="1",
                symbol="ψ",
                default=1.2,
                default_reason="second-order effects count",
                hard_min=1.0,
                hard_max=1.3,
            ),
            positive("width", "Width of the old column, across the moment.", "mm", "b"),
            positive("height", "Height of the old column, in the direction of the moment.", "mm", "h"),
            positive("buckling_length", "Buckling length.", "m", "l_0"),
            OLD_CONCRETE,
            positive("bars", "Old bars on each of the two sides.", "mm**2", "A_s0"),
            OLD_STEEL,
            Param(
                "bar_edge",
                "Distance from the centre of these bars to the near face.",
                unit="mm",
                symbol="a_s0",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("angles", "Area of the angles on each of the two sides, two angles as a rule.", "mm**2", "A_a"),
            Param(
                "angle_strength",
                "Design strength of the angles.",
                unit="MPa",
                symbol="f_a",
                default=215.0,
                default_reason="Q235 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle_modulus",
                "Elastic modulus of the angles.",
                unit="MPa",
                symbol="E_a",
                default=206000.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle_edge",
                "Distance from the centre of the angles to the near face of the old column.",
                unit="mm",
                symbol="a_a",
                default=15.0,
                default_reason="L75 with glue on the corner",
                hard_min=0.0,
            ),
            Param(
                "seismic",
                "The check is one for earthquake.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal use",
            ),
        ),
        outputs=(
            Output("utilization", "Force against the strength.", "percent", "η"),
            Output("strength", "Strength that counts.", "kN", "N_u"),
            Output("central_strength", "Strength under a central force.", "kN", "N_c"),
            Output("old_central_strength", "The same before the work.", "kN", "N_0"),
            Output("eccentric_strength", "Strength at this eccentricity.", "kN", "N_e"),
            Output("eccentricity", "Eccentricity with the extra one.", "mm", "e_i"),
            Output("arm", "Distance from the force to the angles on the tension side.", "mm", "e"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("bar_stress", "Stress in the old bars on the far side, tension positive.", "MPa", "σ_s0"),
            Output("angle_stress", "Stress in the angles on the far side.", "MPa", "σ_a"),
            Output("stability_factor", "Stability factor.", "1", "φ"),
            Output("confinement_factor", "Gain of the concrete from the steel cage.", "1", "ψ_sc"),
        ),
        formulas=(
            "N_c = 0.9·φ·(ψ_sc·f_c0·b·h + 2·f_y0·A_s0 + 2·α_a·f_a·A_a), α_a = 0.9, for earthquake 1",
            "ψ_sc = 1.1 for h/b ≤ 1.5 and h ≤ 600 mm, otherwise 1",
            "N_e = f_c0·b·x + f_y0·A_s0 − σ_s0·A_s0 + α_a·f_a·A_a − σ_a·A_a",
            "N_e·e = f_c0·b·x·(h_0 − x/2) + f_y0·A_s0·(h_0 − a_s0) − σ_s0·A_s0·(a_s0 − a_a) + α_a·f_a·A_a·(h_0 − a_a), h_0 = h − a_a",
            "σ_s0 = 0.0033·E_s·(0.8·(h − a_s0)/x − 1), σ_a = 0.0033·E_a·(0.8·h_0/x − 1), within the design strength",
            "e = e_i + h/2 − a_a, e_i = ψ·M/N + e_a, e_a = 20 mm, above h = 600 mm h/30",
            "N_u = min(N_c, N_e)",
        ),
        assumptions=(
            "Bars and angles are the same on both sides of the column.",
            "The angles are glued with structural adhesive and welded to battens, so that they work with the concrete (8.3).",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle, and the old concrete goes up to C50.",
            "A round column has ψ_sc = 1.15 in the code. It is not covered here.",
            "The angles must run through the floors and be anchored in the foundation. Otherwise they carry no force there.",
            "In an earthquake check divide the strength by γ_RE yourself.",
        ),
        sources=(
            gb50367(
                "8.2.1, 8.2.2, 5.4.3, 8.3.1, 8.3.2",
                "Strength of columns with glued steel angles, eccentricity and details.",
            ),
            gb50010("Table 6.2.15", "Stability factor."),
        ),
        related=(
            "mechanical/R-8503",
            "mechanical/R-8608",
            "mechanical/R-4001",
            "mechanical/R-4105",
        ),
        formula=_formula,
    )
)
