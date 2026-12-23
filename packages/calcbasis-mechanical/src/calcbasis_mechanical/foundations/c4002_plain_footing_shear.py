"""mechanical/C-4002 — Shear in a footing without reinforcement (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import NET, SCOPE, TENSILE, gb50007, positive

CALC_ID = "mechanical/C-4002"


def _formula(v, ctx):
    height = v["height"] / 1000.0
    shear = v["net_pressure"] * v["overhang"] * v["length"]
    resistance = 0.366 * v["tensile_strength"] * 1000.0 * v["length"] * height
    use = shear / resistance
    if use > 1.0 + 1e-9:
        ctx.warn("shear", f"The shear force is {use:.3g} times the resistance. Make the footing higher.")
    needed = v["characteristic_pressure"]
    if needed is not None and needed <= 300.0:
        ctx.warn(
            "not_required",
            "The code asks for this check only when the soil pressure below the overhang is above 300 kPa.",
        )
    return {
        "shear_force": shear,
        "shear_resistance": resistance,
        "utilization": use,
        "needed_height": v["height"] * use,
        "largest_overhang": v["overhang"] / use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear in a footing without reinforcement (GB 50007)",
        version="1.0.0",
        summary="Shear check at the wall, column or step of a plain concrete footing with a high soil pressure, to the note and commentary of GB 50007-2011, 8.1.1.",
        keywords=(
            "plain concrete footing shear",
            "unreinforced footing",
            "shear check",
            "无筋扩展基础",
            "素混凝土基础",
            "抗剪",
            "GB 50007",
        ),
        inputs=(
            positive("net_pressure", "Mean net soil pressure below the overhang, design value.", "kPa", "p_j"),
            positive("overhang", "Overhang beyond the wall, column or step.", "m", "b_2"),
            positive("height", "Height of the section at the wall, column or step.", "mm", "H_0"),
            positive(
                "length",
                "Length of the section.",
                "m",
                "l",
                False,
                default=1.0,
                default_reason="one metre of a strip footing",
            ),
            TENSILE,
            positive(
                "characteristic_pressure",
                "Mean soil pressure below the overhang from the characteristic loads.",
                "kPa",
                "p_k",
                False,
            ),
        ),
        outputs=(
            Output("shear_force", "Shear force in the section.", "kN", "V_s"),
            Output("shear_resistance", "Shear resistance of the plain concrete.", "kN", "V_c"),
            Output("utilization", "Shear force over resistance.", "1", "η"),
            Output("needed_height", "Smallest height for this overhang.", "mm", "H_min"),
            Output("largest_overhang", "Largest overhang for this height.", "m", "b_max"),
        ),
        formulas=(
            "V_s = p_j·b_2·l",
            "V_c = 0.366·f_t·A, A = l·H_0",
            "η = V_s/V_c, H_min = η·H_0, b_max = b_2/η",
        ),
        assumptions=(
            NET,
            "The section is a rectangle.",
        ),
        limitations=(
            SCOPE,
            "Not for footings on rock: there the pressure gathers below the column, and the local pressure on the concrete decides.",
            "Check the height for the spread of the load with mechanical/C-4001 as well.",
        ),
        sources=(gb50007("8.1.1, note 4 and commentary", "Shear check for mean pressures above 300 kPa."),),
        related=(
            "mechanical/C-4001",
            "mechanical/C-4005",
        ),
        formula=_formula,
    )
)
