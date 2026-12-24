"""mechanical/R-8601 — Beam strengthened with a glued steel plate: bending (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._strengthen import (
    LAYERS,
    OLD_CONCRETE,
    OLD_STEEL,
    OLD_TENSION,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
    glued_bending,
    lag_strain,
)

CALC_ID = "mechanical/R-8601"


def _formula(v, ctx):
    area = v["plate_width"] * v["plate_thickness"]
    if v["plate_width"] > v["width"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate is wider than the section.",
            hint="Plates on the sides need the rule of 9.2.10.",
        )
    strength = v["plate_strength"]
    lag = lag_strain(v["first_moment"] * 1e6, v["bars"], v["effective_depth"], v["width"], v["depth"], v["bar_layers"])
    part = glued_bending(v, CALC_ID, strength * area, strength / v["plate_modulus"], lag, strength * v["top_plate"])
    use = 100.0 * v["moment"] * 1e6 / part["counted"]
    if part["capped"]:
        ctx.warn("much_steel", "The compression zone is deeper than allowed. The strength is taken at the limit depth.")
    if part["strength"] > 1.4 * part["before"] * (1.0 + 1e-9):
        ctx.warn("gain_capped", "The gain is above 40 %. Only 1.4 times the old strength counts.")
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened section is still too weak.")
    if v["first_moment"] * 1e6 > part["before"] * (1.0 + 1e-9):
        ctx.warn(
            "old_overloaded",
            "The moment during the work is above the strength of the old section. Take load off first.",
        )
    if v["plate_thickness"] > 10.0:
        ctx.warn("thick_plate", "The plates of one face may be 10 mm thick in total at most (9.2.12).")
    bond = min(max(0.5 * v["old_tension_strength"], 0.5), 0.8)
    return {
        "utilization": use,
        "strength": part["counted"] / 1e6,
        "section_strength": part["strength"] / 1e6,
        "old_strength": part["before"] / 1e6,
        "largest_strength": 1.4 * part["before"] / 1e6,
        "extension": strength * v["plate_thickness"] / bond + 200.0,
        "bond_strength": bond,
        "plate_use": part["use"],
        "plate_stress": part["use"] * strength,
        "lag_strain": 1000.0 * lag,
        "depth": part["x"],
        "largest_depth": part["most"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with a glued steel plate: bending (GB 50367)",
        version="1.0.0",
        summary="Bending strength of a rectangular concrete beam or slab with steel plates glued to the tension face, and to the compression face if wanted, with the strain already present, and the length the plate must run on, to GB 50367.",
        keywords=(
            "strengthening",
            "bonded steel plate",
            "glued plate",
            "beam",
            "bending strength",
            "anchorage length",
            "GB 50367",
            "粘贴钢板加固",
            "粘钢加固",
            "受弯",
            "二次受力",
            "滞后应变",
            "延伸长度",
        ),
        inputs=(
            positive("moment", "Design moment after the work.", "kN*m", "M"),
            not_negative(
                "first_moment",
                "Moment that acts while the plate is glued on, characteristic value. 0 if all load is off.",
                "kN*m",
                "M_0k",
            ),
            positive("width", "Width of the section.", "mm", "b"),
            positive("depth", "Depth of the section.", "mm", "h"),
            positive("effective_depth", "Depth from the compression face to the old bars.", "mm", "h_0"),
            OLD_CONCRETE,
            OLD_TENSION,
            positive("bars", "Old tension bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            LAYERS,
            Param(
                "top_bars",
                "Old compression bars.",
                unit="mm**2",
                symbol="A_s2",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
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
            positive("plate_width", "Width of the plate on the tension face, all strips together.", "mm", "b_sp"),
            positive("plate_thickness", "Thickness of the plate, all layers together.", "mm", "t_sp"),
            Param(
                "plate_strength",
                "Design strength of the plate.",
                unit="MPa",
                symbol="f_sp",
                default=215.0,
                default_reason="Q235 plate up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_modulus",
                "Modulus of the plate.",
                unit="MPa",
                symbol="E_sp",
                default=206000.0,
                default_reason="steel plate",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_plate",
                "Area of a plate glued to the compression face.",
                unit="mm**2",
                symbol="A_sp2",
                default=0.0,
                default_reason="no such plate",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Design moment against the strength that counts.", "percent", "η"),
            Output("strength", "Bending strength that counts.", "kN*m", "M_u"),
            Output("section_strength", "Bending strength of the section by itself.", "kN*m", "M_s"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("largest_strength", "Most that this method may reach.", "kN*m", "M_max"),
            Output("extension", "Length the plate must run on from the section where it is fully used.", "mm", "l_sp"),
            Output("bond_strength", "Bond strength between plate and concrete.", "MPa", "f_bd"),
            Output("plate_use", "Share of the plate strength that is reached.", "1", "ψ_sp"),
            Output("plate_stress", "Stress in the plate at failure.", "MPa", "σ_sp"),
            Output("lag_strain", "Strain in the face when the plate is glued on, in thousandths.", "1", "ε_sp0"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("largest_depth", "Largest depth that is allowed.", "mm", "x_b"),
        ),
        formulas=(
            "f_c0·b·x = ψ_sp·f_sp·A_sp + f_y0·A_s0 − f_y0·A_s2 − f_sp·A_sp2, A_sp = b_sp·t_sp",
            "M_s = f_c0·b·x·(h − x/2) + f_y0·A_s2·(h − a_2) + f_sp·A_sp2·h − f_y0·A_s0·(h − h_0)",
            "ψ_sp = (0.8·0.0033·h/x − 0.0033 − ε_sp0)/(f_sp/E_sp) ≤ 1",
            "ε_sp0 = α_sp·M_0k/(E_s·A_s0·h_0), α_sp from table 9.2.9",
            "x ≤ x_b = 0.85·ξ_b·h_0",
            "M_u = min(M_s, M_max), M_max = 1.4·M_u0",
            "l_sp = f_sp·t_sp/f_bd + 200 mm, f_bd = 0.5·f_t0, from 0.5 to 0.8 MPa",
        ),
        assumptions=(
            "Plane sections stay plane, and the plate does not come off.",
            "With x < 2·a_2 the moments are taken about the compression bars.",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle. The old concrete must be at least C15.",
            "The option to take 0.9·α_sp at low bar stress is not used, which is safe.",
            "Check that shear does not fail first, and fix the plate ends as 9.6 asks.",
        ),
        sources=(
            gb50367(
                "9.2.1 to 9.2.12, 3.2.4",
                "Bending strength with a glued plate, strain before the work, extension and largest gain.",
            ),
        ),
        related=(
            "mechanical/R-8606",
            "mechanical/R-8501",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
