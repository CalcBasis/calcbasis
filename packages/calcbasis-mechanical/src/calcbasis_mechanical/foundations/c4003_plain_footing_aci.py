"""mechanical/C-4003 — Plain concrete footing: bending, shear and punching (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import INCH, PSI, aci318, root_psi
from ._codes import SCOPE_CODES as SCOPE
from ._gb import positive

CALC_ID = "mechanical/C-4003"


def _formula(v, ctx):
    load, fc = v["factored_load"], v["concrete_strength"]
    wall = v["support"] == "wall"
    width, c1 = v["width"], v["support_width"]
    length, c2 = v["length"], v["support_length"]
    if not wall and (length is None or c2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a footing below a column needs length and support_length.",
            hint="For a wall choose support = wall; the load is then per metre.",
        )
    if wall:
        length = c2 = 1000.0
    if c1 >= width or (not wall and c2 >= length):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column or wall is as wide as the footing.", hint="Check the sides."
        )
    actual = v["thickness"]
    lost = 2.0 * INCH if v["cast_against_soil"] == "yes" else 0.0
    h = actual - lost
    if h <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing is left of the footing after the 2 in. that ACI takes off.",
            hint="Make it thicker.",
        )
    if actual < 8.0 * INCH * (1.0 - 1e-6):
        ctx.warn("too_thin", "ACI 318-95, 22.7.4, asks for a thickness of at least 8 in. (203 mm).")
    if fc < 2500.0 * PSI * (1.0 - 1e-6):
        ctx.warn("weak_concrete", "ACI 318-95, 22.2.4, asks for at least 2500 psi (17.2 MPa).")
    phi, root = 0.65, root_psi(fc) * PSI
    q = load * 1e3 / (width * length)
    sides = [(width - c1) / 2.0] if wall else [(width - c1) / 2.0, (length - c2) / 2.0]
    arm = max(sides)
    tension = 3.0 * q * (arm / h) ** 2
    shear = q * max(arm - h, 0.0) / h
    result = {
        "bending_utilization": 100.0 * tension / (phi * 5.0 * root),
        "shear_utilization": 100.0 * shear / (phi * 4.0 / 3.0 * root),
        "needed_thickness": arm * math.sqrt(3.0 * q / (phi * 5.0 * root)) + lost,
        "soil_pressure": 1000.0 * q,
        "counted_thickness": h,
        "bending_stress": tension,
        "overhang": arm,
    }
    if not wall:
        inside = (c1 + h) * (c2 + h)
        out = max(1.0 - inside / (width * length), 0.0) if c1 + h < width and c2 + h < length else 0.0
        around = 2.0 * (c1 + c2 + 2.0 * h)
        beta = max(c1, c2) / min(c1, c2)
        stress = min(4.0 / 3.0 + 8.0 / (3.0 * beta), 2.66) * root
        result["punching_utilization"] = 100.0 * load * 1e3 * out / (phi * stress * around * h)
        spread = min(math.sqrt(min(width / c1, length / c2) ** 2), 2.0, 1.0 + 4.0 * actual / max(c1, c2))
    else:
        spread = min(math.sqrt(width / c1), math.sqrt(1.0 + 4.0 * actual / c1), 2.0)
    result["bearing_utilization"] = 100.0 * load * 1e3 / (phi * 0.85 * fc * spread * c1 * c2)
    result["utilization"] = max(value for name, value in result.items() if name.endswith("_utilization"))
    if result["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "footing_too_weak", "The footing is too thin or its concrete too weak. Make it thicker, or reinforce it."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Plain concrete footing: bending, shear and punching (ACI 318-95)",
        version="1.0.0",
        summary="Checks a footing without reinforcement below a column, pedestal or wall for bending, one-way shear, punching and bearing, to ACI 318-95, 22.7, and gives the thickness it needs.",
        keywords=(
            "美标不配筋的基础厚度",
            "不配筋的基础",
            "plain concrete footing",
            "unreinforced footing",
            "ACI 318 Chapter 22",
            "footing thickness",
            "punching plain concrete",
            "structural plain concrete",
            "素混凝土基础",
            "无筋扩展基础",
            "美标素混凝土基础",
            "无筋基础厚度",
            "ACI 318",
        ),
        inputs=(
            Param(
                "support",
                "column: column or pedestal on a pad; load in kN. wall: wall on a strip; give the load of one metre.",
                kind="choice",
                choices=("column", "wall"),
            ),
            positive(
                "factored_load",
                "Factored load on top of the footing, for a wall the load of 1 m of its length. The weight of the footing does not bend it.",
                "kN",
                "P_u",
            ),
            positive("width", "Width of the footing.", "mm", "B"),
            positive("length", "Length of the footing below a column.", "mm", "L", False),
            positive("support_width", "Width of the column or wall, along the width of the footing.", "mm", "c_1"),
            positive("support_length", "Other side of the column.", "mm", "c_2", False),
            positive("thickness", "Thickness of the footing.", "mm", "t"),
            positive("concrete_strength", "Specified cylinder strength of the concrete.", "MPa", "f_c'"),
            Param(
                "cast_against_soil",
                "Concrete cast against the soil counts with 2 in. less.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the usual case, on the safe side",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the utilizations.", "percent", "η"),
            Output("bending_utilization", "Bending at the face of the column or wall.", "percent", "η_m"),
            Output("shear_utilization", "Shear at a distance h from the face.", "percent", "η_v"),
            Output("punching_utilization", "Punching at h/2 around the column.", "percent", "η_p"),
            Output("bearing_utilization", "Pressure of the column on the footing.", "percent", "η_b"),
            Output("needed_thickness", "Thickness that bending needs.", "mm", "t_n"),
            Output("soil_pressure", "Factored soil pressure without the weight of the footing.", "kPa", "q_u"),
            Output("counted_thickness", "Thickness that counts.", "mm", "h"),
            Output("bending_stress", "Tension at the bottom.", "MPa", "f_b"),
            Output("overhang", "Largest overhang beyond the face.", "mm", "a"),
        ),
        formulas=(
            "q_u = P_u/(B·L), h = t − 2 in. for concrete cast against soil",
            "f_b = 3·q_u·(a/h)², η_m = f_b/(0.65·5·√f_c') (psi)",
            "η_v = q_u·(a − h)/h/(0.65·4/3·√f_c')",
            "η_p = q_u·(B·L − (c_1 + h)·(c_2 + h))/(0.65·v_n·b_o·h), b_o = 2·(c_1 + c_2 + 2·h)",
            "v_n = (4/3 + 8/(3·β_c))·√f_c' ≤ 2.66·√f_c', β_c = long over short side of the column",
            "η_b = P_u/(0.65·0.85·f_c'·k·c_1·c_2), k = √(A_2/A_1) ≤ 2",
            "t_n = a·√(3·q_u/(0.65·5·√f_c')) + 2 in.",
            "η = max(η_m, η_v, η_p, η_b)",
        ),
        assumptions=(
            "The load is in the middle and the soil pressure is even.",
            "The column or wall is of concrete. For masonry walls the section for bending lies halfway between the middle and the edge of the wall (22.7.5), so the overhang is larger.",
        ),
        limitations=(
            SCOPE,
            "ACI 318-95 is an old edition, used because its text is public; newer editions use other factors for loads and strength.",
            "Not for footings on piles (22.7.3).",
            "Take the size of the base from unfactored loads and the allowable soil pressure (22.7.2).",
        ),
        sources=(
            aci318(
                "9.3.5, 10.17, 22.4.8, 22.5 and 22.7",
                "Strength of plain concrete, critical sections and least thickness.",
            ),
        ),
        related=(
            "mechanical/C-1410",
            "mechanical/C-4001",
            "mechanical/C-4004",
            "mechanical/C-4201",
        ),
        formula=_formula,
    )
)
