"""mechanical/C-8302 — Anvil pad of a forging hammer (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._hammer import REBOUND, impact_speed
from ._machine import SCOPE

CALC_ID = "mechanical/C-8302"
# nominal mass in t: timber pad, rubber pad, concrete below the pad, all in mm (Tables 6.1.9 and 6.1.11)
_LEAST = (
    (0.25, 150.0, 20.0, 800.0),
    (0.40, 200.0, 20.0, 800.0),
    (0.50, 250.0, 20.0, 800.0),
    (0.75, 300.0, 30.0, 800.0),
    (1.0, 400.0, 30.0, 1000.0),
    (2.0, 500.0, 40.0, 1200.0),
    (3.0, 600.0, 60.0, 1750.0),
    (5.0, 700.0, 80.0, 2000.0),
    (10.0, 1000.0, None, 2750.0),
    (16.0, 1200.0, None, 3500.0),
    (20.0, 1400.0, None, 4000.0),
    (25.0, 1600.0, None, 4500.0),
)


def _formula(v, ctx):
    speed = impact_speed(v, CALC_ID)
    nominal = v["nominal_mass"]
    row = next((r for r in _LEAST if nominal <= r[0] * (1.0 + 1e-9)), None)
    if row is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tables end at hammers of 25 t.",
            hint="Larger hammers need a special design.",
        )
    table = row[1] if v["pad"] == "timber" else row[2]
    if table is None:
        raise CalcError("out_of_scope", f"{CALC_ID}: rubber pads are for hammers up to 5 t.", hint="Use timber.")
    e, strength = v["pad_modulus"] * 1e3, v["pad_strength"] * 1e3
    push = REBOUND[v["work"]] * v["falling_weight"] * speed
    hold = v["anvil_weight"] * v["anvil_area"]
    wanted = push**2 * e / (strength**2 * hold)
    least = max(wanted, table / 1000.0)
    used = least if v["pad_thickness"] is None else v["pad_thickness"] / 1000.0
    move = push * math.sqrt(used / (e * hold))
    stress = e * move / used
    if used < least * (1.0 - 1e-9):
        ctx.warn("thin_pad", f"The pad needs {least * 1000.0:.4g} mm.")
    result = {
        "least_thickness": least * 1e3,
        "strength_thickness": wanted * 1e3,
        "table_thickness": table,
        "thickness_used": used * 1e3,
        "anvil_displacement": move * 1e3,
        "pad_stress": stress / 1e3,
        "stress_utilization": 100.0 * stress / strength,
        "concrete_below": row[3],
        "impact_speed_used": speed,
    }
    if v["allowed_displacement"] is not None:
        use = 100.0 * result["anvil_displacement"] / v["allowed_displacement"]
        result["displacement_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "anvil_moves_too_much", f"The anvil moves {use:.4g} % of the limit. A thinner or harder pad moves less."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anvil pad of a forging hammer (GB 50040)",
        version="1.0.0",
        summary="Thickness of the timber or rubber pad below the anvil of a forging hammer, movement of the anvil and least concrete below the pad, to GB 50040-2020, 6.1.8 to 6.1.11.",
        keywords=(
            "anvil",
            "hammer pad",
            "timber pad",
            "rubber pad",
            "forging hammer",
            "anvil displacement",
            "pad thickness",
            "GB 50040",
            "砧座",
            "砧座垫层",
            "木垫",
            "橡胶垫",
            "垫层厚度",
            "砧座振动位移",
            "锻锤基础",
        ),
        inputs=(
            Param(
                "drive",
                "How the falling weight gets its speed. single_acting: free fall. double_acting: steam or air pushes it. energy: from the blow energy of the maker. given: you enter the speed.",
                kind="choice",
                choices=("single_acting", "double_acting", "energy", "given"),
            ),
            positive("falling_weight", "True weight of the falling parts.", "kN", "G_0"),
            positive("stroke", "Largest stroke.", "m", "H", False),
            positive("steam_pressure", "Largest pressure in the cylinder, double acting.", "kPa", "P_0", False),
            positive("piston_area", "Area of the piston, double acting.", "m**2", "A_0", False),
            positive("blow_energy", "Largest blow energy.", "kJ", "E_1", False),
            positive("impact_speed", "Speed at impact, for given.", "m/s", "v_g", False),
            Param(
                "work",
                "What is forged. die_steel: steel in dies. die_nonferrous: other metals in dies. open: free forging.",
                kind="choice",
                choices=("die_steel", "die_nonferrous", "open"),
            ),
            positive("nominal_mass", "Nominal mass of the falling parts, for the tables.", "t", "m_0"),
            positive("anvil_weight", "Weight of the anvil; in die forging with the frame.", "kN", "G_h"),
            positive("anvil_area", "Area of the bottom of the anvil.", "m**2", "A_1"),
            Param("pad", "Pad below the anvil.", kind="choice", choices=("timber", "rubber")),
            positive("pad_modulus", "Elastic modulus of the pad.", "MPa", "E"),
            positive("pad_strength", "Design compression strength of the pad.", "MPa", "f_c"),
            positive(
                "pad_thickness",
                "Total thickness of the pad you chose. Leave out to use the least one.",
                "mm",
                "d_1",
                False,
            ),
            positive("allowed_displacement", "Allowed amplitude of the anvil.", "mm", "u_a", False),
        ),
        outputs=(
            Output("least_thickness", "Least total thickness of the pad.", "mm", "d_min"),
            Output("strength_thickness", "Thickness needed for the strength of the pad.", "mm", "d_0"),
            Output("table_thickness", "Least thickness from the table.", "mm", "d_t"),
            Output("thickness_used", "Thickness that was used.", "mm", "d_u"),
            Output("anvil_displacement", "Vertical amplitude of the anvil on the pad.", "mm", "u_z1"),
            Output("pad_stress", "Dynamic stress in the pad.", "MPa", "σ_p"),
            Output("stress_utilization", "Stress over strength.", "percent", "η_σ"),
            Output("concrete_below", "Least thickness of the concrete below the pad.", "mm", "h_1"),
            Output("impact_speed_used", "Speed of the falling parts at impact.", "m/s", "v_0"),
            Output("displacement_utilization", "Displacement over the allowed one.", "percent", "η_u"),
        ),
        formulas=(
            "single acting: v_0 = 0.9·√(2·g·H)",
            "double acting: v_0 = 0.65·√(2·g·H·(P_0·A_0 + G_0)/G_0)",
            "energy: v_0 = √(2.2·g·E_1/G_0)",
            "d_0 = ψ_e²·G_0²·v_0²·E/(f_c²·G_h·A_1)",
            "d_min = max(d_0, d_t)",
            "u_z1 = ψ_e·G_0·v_0·√(d_u/(E·G_h·A_1))",
            "σ_p = E·u_z1/d_u",
            "ψ_e = 0.5 steel in dies, 0.35 other metals in dies, 0.4 free forging, in s/√m",
        ),
        assumptions=(
            "The anvil is rigid and the pad works as a spring; the block below stands still.",
            "Between two sizes of the tables the values of the larger hammer are used.",
        ),
        limitations=(
            SCOPE,
            "The standard prints G_0 without the square in the formula for d_0. The units do not fit then, and with the square the stress is just f_c in the formula for the movement. The square is used here.",
            "Timber across the grain is laid in crossed layers of at least 150 mm. Timber and rubber must be of the classes in 6.1.2.",
            "The allowed movement of the anvil is in the standard for allowed vibration.",
        ),
        sources=(gb50040("6.1.6, 6.1.8, 6.1.9 and 6.1.11", "Movement of the anvil, pad and concrete below it."),),
        related=(
            "mechanical/C-8301",
            "mechanical/C-8305",
        ),
        formula=_formula,
    )
)
