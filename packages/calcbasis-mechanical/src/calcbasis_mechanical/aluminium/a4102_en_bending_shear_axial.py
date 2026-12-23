"""mechanical/A-4102 — bending, shear and axial force on aluminium I-sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, PROOF, bad, between, choice, en1999, load, outside, passes, positive

CALC_ID = "mechanical/A-4102"


def _formula(v, ctx):
    height, width, flange, web = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    clear = height - 2.0 * flange
    if clear <= 0.0 or web >= width:
        raise bad("The sizes do not form an I-section.", "Check depth, widths and thicknesses.")
    ratio = v["shear"] / v["shear_resistance"]
    if ratio > 1.0 + EPS:
        raise outside(CALC_ID, "the shear force is above the shear resistance.", "Use a thicker web (A-3402).")
    lost = (2.0 * ratio - 1.0) ** 2 if ratio > 0.5 else 0.0
    strength = v["proof_strength"] / v["gamma_m1"]
    divisor = 4.0 if v["section_class"] == "class_1_2" else 6.0
    axial = (2.0 * width * flange + (1.0 - lost) * clear * web) * strength / 1.0e3
    bending = (flange * width * (height - flange) + (1.0 - lost) * web * clear**2 / divisor) * strength / 1.0e6
    part, moment = v["force"] / axial, v["moment"] / bending
    shape = v["shape_factor"]
    exponent = 1.0 if shape is None else between(shape**2, 1.0, 1.56)
    value = part**exponent + moment
    passes(ctx, value, "The section")
    return {
        "utilization": value,
        "axial_resistance": axial,
        "moment_resistance": bending,
        "shear_ratio": ratio,
        "strength_loss": lost,
        "axial_ratio": part,
        "moment_ratio": moment,
        "axial_exponent": exponent,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending, shear and axial force on aluminium I-sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an aluminium I-section with equal flanges under a moment, a shear force and an axial "
            "force at the same place, by Eurocode 9. High shear weakens the web."
        ),
        keywords=(
            "bending shear and axial force aluminium I-section",
            "reduced yield strength web shear aluminum M V N",
            "EN 1999 6.2.10 combined M N V",
            "铝合金 工字形 弯剪轴 共同作用",
            "欧标 铝合金 截面 弯矩剪力轴力",
        ),
        inputs=(
            load("force", "Design axial force.", "kN", "N_Ed"),
            load("moment", "Design moment about the strong axis.", "kN*m", "M_Ed"),
            load("shear", "Design shear force.", "kN", "V_Ed"),
            positive("shear_resistance", "Shear resistance (A-3402).", "kN", "V_Rd"),
            choice("section_class", "Class of the section (A-1503).", "class_1_2", "class_3"),
            positive("depth", "Total depth.", "mm", "h"),
            positive("flange_width", "Flange width.", "mm", "b_f"),
            positive("flange_thickness", "Flange thickness.", "mm", "t_f"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive(
                "shape_factor",
                "Shape factor about the strong axis, for the better exponent.",
                "1",
                "α_y",
                hard_max=3.0,
                required=False,
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Value of the interaction; at most 1.", "1", "K"),
            Output("axial_resistance", "Axial resistance with the weakened web.", "kN", "N_V,Rd"),
            Output("moment_resistance", "Bending resistance with the weakened web.", "kN*m", "M_V,Rd"),
            Output("shear_ratio", "Shear force over resistance.", "1", "V_Ed/V_Rd"),
            Output("strength_loss", "Lost share of the web strength.", "1", "ρ"),
            Output("axial_ratio", "Axial force over resistance.", "1", "n", intermediate=True),
            Output("moment_ratio", "Moment over resistance.", "1", "m", intermediate=True),
            Output("axial_exponent", "Exponent on the axial force.", "1", "ξ_0", intermediate=True),
        ),
        formulas=(
            "ρ = (2·V_Ed/V_Rd − 1)² above V_Ed = 0.5·V_Rd, otherwise 0",
            "N_V,Rd = (2·b_f·t_f + (1 − ρ)·h_w·t_w)·f_o/γ_M1, h_w = h − 2·t_f",
            "M_V,Rd = (b_f·t_f·(h − t_f) + (1 − ρ)·t_w·h_w²/4)·f_o/γ_M1, class 3: 6 instead of 4",
            "K = (N_Ed/N_V,Rd)^ξ_0 + M_Ed/M_V,Rd ≤ 1",
            "ξ_0 = 1, or α_y² between 1 and 1.56",
        ),
        assumptions=("Equal flanges, no welds and no root fillets counted.",),
        limitations=(
            EN_NOTE,
            ("Class 4 or welded sections: work out the resistances with (1 − ρ)·f_o in the web and use A-4101."),
            "Slender webs that buckle in shear: use A-5205.",
            "Buckling of the member is a separate check: A-4103 and A-4104.",
        ),
        sources=(en1999("6.2.10, 6.2.8 and 6.2.9.1", "Bending, shear and axial force."),),
        related=(
            "mechanical/A-4101",
            "mechanical/A-3403",
            "mechanical/A-5205",
        ),
        formula=_formula,
    )
)
