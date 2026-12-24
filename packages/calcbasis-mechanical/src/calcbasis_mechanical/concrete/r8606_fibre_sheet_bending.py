"""mechanical/R-8606 — Beam strengthened with carbon fibre sheets or strips: bending (GB 50367)."""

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

CALC_ID = "mechanical/R-8606"


def _formula(v, ctx):
    if v["fibre_width"] > v["width"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the fibre is wider than the section.",
            hint="Fibre on the sides needs the rule of 10.2.9.",
        )
    layers, thick, strength = v["layers"], v["layer_thickness"], v["fibre_strength"]
    sheet = v["form"] == "sheet"
    reduce = min(1.16 - layers * v["fibre_modulus"] * thick / 308000.0, 0.90) if sheet else 1.0
    if reduce <= 0.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the sheets are too thick and stiff together.", hint="Use fewer layers."
        )
    if layers > (4 if sheet else 2):
        ctx.warn("many_layers", "Use at most 4 layers of sheet or 2 layers of strip (10.2.11).")
    area = layers * thick * v["fibre_width"]
    lag = lag_strain(v["first_moment"] * 1e6, v["bars"], v["effective_depth"], v["width"], v["depth"], v["bar_layers"])
    part = glued_bending(v, CALC_ID, strength * reduce * area, v["fibre_strain"], lag)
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
    bond = min(max(0.4 * v["old_tension_strength"], 0.4), 0.7)
    return {
        "utilization": use,
        "strength": part["counted"] / 1e6,
        "section_strength": part["strength"] / 1e6,
        "old_strength": part["before"] / 1e6,
        "largest_strength": 1.4 * part["before"] / 1e6,
        "extension": strength * layers * thick / bond + 200.0,
        "bond_strength": bond,
        "fibre_area": area,
        "layer_factor": reduce,
        "fibre_use": part["use"],
        "fibre_stress": part["use"] * strength,
        "lag_strain": 1000.0 * lag,
        "depth": part["x"],
        "largest_depth": part["most"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with carbon fibre sheets or strips: bending (GB 50367)",
        version="1.0.0",
        summary="Bending strength of a rectangular concrete beam or slab with fibre sheets or strips glued to the tension face, with the strain already present, and the length the fibre must run on, to GB 50367.",
        keywords=(
            "strengthening",
            "carbon fibre",
            "CFRP",
            "FRP",
            "fiber sheet",
            "beam",
            "bending strength",
            "GB 50367",
            "碳纤维加固",
            "纤维复合材",
            "粘贴碳纤维布",
            "受弯",
            "二次受力",
            "延伸长度",
        ),
        inputs=(
            positive("moment", "Design moment after the work.", "kN*m", "M"),
            not_negative(
                "first_moment",
                "Moment that acts while the fibre is glued on, characteristic value. 0 if all load is off.",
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
            Param(
                "form",
                "sheet is woven and soaked on site. strip comes as a hard plate.",
                kind="choice",
                choices=("sheet", "strip"),
                default="sheet",
                default_reason="usual for beams",
            ),
            positive("fibre_width", "Width of the fibre on the tension face, all strips together.", "mm", "b_f"),
            positive("layer_thickness", "Thickness of one layer, for sheets that of the fibre alone.", "mm", "t_f"),
            Param(
                "layers",
                "Number of layers.",
                whole=True,
                unit="1",
                symbol="n_f",
                hard_min=1,
                default=1,
                default_reason="one layer",
            ),
            positive(
                "fibre_strength",
                "Design strength of the fibre from tables 4.3.4, for example 2300 MPa for sheets of high-strength carbon I in normal members and 1600 MPa in important ones.",
                "MPa",
                "f_f",
            ),
            positive(
                "fibre_modulus",
                "Design modulus of the fibre from table 4.3.5, for example 230000 MPa for sheets of high-strength carbon I.",
                "MPa",
                "E_f",
            ),
            Param(
                "fibre_strain",
                "Design strain of the fibre from table 4.3.5: 0.01 for carbon in normal members and 0.007 in important ones.",
                unit="1",
                symbol="ε_f",
                default=0.007,
                default_reason="the safe value for carbon",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.02,
            ),
        ),
        outputs=(
            Output("utilization", "Design moment against the strength that counts.", "percent", "η"),
            Output("strength", "Bending strength that counts.", "kN*m", "M_u"),
            Output("section_strength", "Bending strength of the section by itself.", "kN*m", "M_s"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("largest_strength", "Most that this method may reach.", "kN*m", "M_max"),
            Output("extension", "Length the fibre must run on from the section where it is fully used.", "mm", "l_c"),
            Output("bond_strength", "Bond strength between fibre and concrete.", "MPa", "f_fv"),
            Output("fibre_area", "Area of the fibre.", "mm**2", "A_f"),
            Output("layer_factor", "Factor for several layers.", "1", "k_m"),
            Output("fibre_use", "Share of the fibre strength that is reached.", "1", "ψ_f"),
            Output("fibre_stress", "Stress in the fibre at failure.", "MPa", "σ_f"),
            Output("lag_strain", "Strain in the face when the fibre is glued on, in thousandths.", "1", "ε_f0"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("largest_depth", "Largest depth that is allowed.", "mm", "x_b"),
        ),
        formulas=(
            "f_c0·b·x = ψ_f·f_f·k_m·A_f + f_y0·A_s0 − f_y0·A_s2, A_f = n_f·t_f·b_f",
            "M_s = f_c0·b·x·(h − x/2) + f_y0·A_s2·(h − a_2) − f_y0·A_s0·(h − h_0)",
            "ψ_f = (0.8·0.0033·h/x − 0.0033 − ε_f0)/ε_f ≤ 1",
            "k_m = 1.16 − n_f·E_f·t_f/308000 ≤ 0.90 for sheets, 1 for strips",
            "ε_f0 = α_f·M_0k/(E_s·A_s0·h_0), α_f from table 10.2.8",
            "x ≤ x_b = 0.85·ξ_b·h_0",
            "M_u = min(M_s, M_max), M_max = 1.4·M_u0",
            "l_c = f_f·A_f/(f_fv·b_f) + 200 mm, f_fv = 0.4·f_t0, from 0.4 to 0.7 MPa",
        ),
        assumptions=(
            "Plane sections stay plane, and the fibre does not come off.",
            "With x < 2·a_2 the moments are taken about the compression bars.",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle. The old concrete must be at least C15.",
            "The option to take 0.9·α_f at low bar stress is not used, which is safe.",
            "Check that shear does not fail first, and fix the fibre ends as 10.9 asks.",
        ),
        sources=(
            gb50367(
                "10.2.1 to 10.2.11, 4.3.4, 4.3.5, 3.2.4",
                "Bending strength with glued fibre, strain before the work, extension and largest gain.",
            ),
        ),
        related=(
            "mechanical/R-8601",
            "mechanical/R-8607",
            "mechanical/R-8501",
        ),
        formula=_formula,
    )
)
