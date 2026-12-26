"""mechanical/J-6505 — spaced timber column with packs or gussets (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, column_factor, en1995, wrong

CALC_ID = "mechanical/J-6505"


_ETA = {  # Table C.1: permanent and long-term, medium-term and short-term
    "packs_glued": (1.0, 1.0),
    "packs_nailed": (4.0, 3.0),
    "packs_bolted": (3.5, 2.5),
    "gussets_glued": (3.0, 2.0),
    "gussets_nailed": (6.0, 4.5),
}


def _formula(v, ctx):
    count, depth, gap = int(v["shafts"]), v["shaft_depth"], v["clear_distance"]
    if count < 2:
        raise wrong(CALC_ID, "a spaced column has at least two shafts.", "Give 2, 3 or 4 shafts.")
    packs = v["connection"].startswith("packs")
    if gap > (3.0 if packs else 6.0) * depth * (1.0 + 1e-9):
        ctx.warn("wide_gap", "The shafts stand further apart than 3 thicknesses with packs or 6 with gussets.")
    if v["pack_length"] < (1.5 if packs else 2.0) * gap * (1.0 - 1e-9):
        ctx.warn("short_packs", "Packs must be 1.5 times and gussets 2 times as long as the gap is wide.")
    if 3.0 * v["pack_spacing"] > v["length"] * (1.0 + 1e-9):
        ctx.warn("few_bays", "The column needs at least three bays between packs.")
    area, step = count * v["shaft_width"] * depth, depth + gap
    offsets = [step * (i - (count - 1) / 2.0) for i in range(count)]
    inertia = v["shaft_width"] * sum(depth**3 / 12.0 + depth * z**2 for z in offsets)
    solid = 1000.0 * v["length"] * math.sqrt(area / inertia)
    shaft = max(math.sqrt(12.0) * 1000.0 * v["pack_spacing"] / depth, 30.0)
    eta = _ETA[v["connection"]][v["duration"] == "short"]
    slender = math.sqrt(solid**2 + eta * count / 2.0 * shaft**2)
    stiff = math.sqrt(v["compressive_strength_k"] / v["modulus_5"]) / math.pi
    factor = column_factor(slender * stiff, v["timber"])
    other = column_factor(math.sqrt(12.0) * 1000.0 * v["length"] / v["shaft_width"] * stiff, v["timber"])
    full = v["compressive_strength"] * area / 1000.0
    shear = v["axial_force"] * min(max(slender, 30.0), 60.0) / (3600.0 * factor)
    capacity = full * min(factor, other)
    if v["axial_force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column buckles under this force.")
    return {
        "utilization": v["axial_force"] / capacity,
        "capacity": capacity,
        "capacity_z": full * factor,
        "capacity_y": full * other,
        "effective_slenderness": slender,
        "solid_slenderness": solid,
        "shaft_slenderness": shaft,
        "buckling_factor": factor,
        "shear_force": shear,
        "pack_shear": 1000.0 * shear * v["pack_spacing"] / step,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Spaced timber column with packs or gussets (Eurocode 5)",
        version="1.0.0",
        summary="Buckling of a column of two to four equal shafts that packs or gussets hold apart, with the forces on the packs and their fasteners.",
        keywords=(
            "spaced column",
            "packs",
            "gussets",
            "effective slenderness",
            "分肢柱",
            "填块",
            "缀板",
            "换算长细比",
            "EN 1995-1-1",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "timber",
                "solid: solid timber. glulam: glued laminated timber or LVL.",
                kind="choice",
                choices=("solid", "glulam"),
            ),
            Param("shafts", "Number of equal shafts, 2 to 4.", symbol="n", hard_min=1.0, whole=True, hard_max=4.0),
            Param(
                "shaft_width",
                "Width of a shaft, along the packs' free edge (y direction).",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_depth",
                "Thickness of a shaft, in the direction in which the shafts stand apart (z).",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_distance",
                "Clear distance between two shafts.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length", "Buckling length of the column.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pack_spacing",
                "Distance between the centres of the packs.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pack_length",
                "Length of a pack or gusset along the column.",
                unit="mm",
                symbol="l_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "connection",
                "How the shafts are joined. packs_bolted needs connectors in the joints.",
                kind="choice",
                choices=("packs_glued", "packs_nailed", "packs_bolted", "gussets_glued", "gussets_nailed"),
            ),
            Param(
                "duration",
                "Load duration: long for permanent and long-term loads, short for medium-term and short-term loads.",
                kind="choice",
                choices=("long", "short"),
                required=False,
                default="long",
                default_reason="the larger factors",
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_5",
                "Modulus of elasticity along the grain, 5 % value.",
                unit="MPa",
                symbol="E_0,05",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force", "Design axial force.", unit="kN", symbol="F_c,d", hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Smaller buckling load of both directions.", "kN", "F_R"),
            Output("capacity_z", "Buckling load across the gaps, as one column.", "kN", "F_Rz"),
            Output("capacity_y", "Buckling load the other way, sum of the shafts.", "kN", "F_Ry"),
            Output("effective_slenderness", "Slenderness with the slip and bending of the shafts.", "1", "λ_ef"),
            Output("solid_slenderness", "Slenderness as if the shafts were one piece.", "1", "λ"),
            Output("shaft_slenderness", "Slenderness of a shaft between packs, at least 30.", "1", "λ_1"),
            Output("buckling_factor", "Factor for buckling across the gaps.", "1", "k_c"),
            Output("shear_force", "Design shear force of the column.", "kN", "V_d"),
            Output("pack_shear", "Shear force T_d on a pack or gusset.", "kN", "T_d"),
        ),
        formulas=(
            "λ_ef = √(λ² + η·n/2·λ_1²)",
            "λ = l·√(A_tot/I_tot), λ_1 = √12·l_1/h ≥ 30",
            "F_R = k_c·f_c,0,d·A_tot",
            "V_d = F_c,d·λ_ef/(3600·k_c), with λ_ef from 30 to 60",
            "T_d = V_d·l_1/a_1, a_1 = a + h",
        ),
        assumptions=(
            "The shafts are equal, the load acts in the middle and the column is hinged at both ends for the buckling length given.",
            "For four shafts the second moment of area follows from statics; the standard prints it for two and three.",
        ),
        limitations=(
            EC5_SCOPE,
            "The joints need at least four nails or two bolts with connectors in each shear plane, and nailed ones at least four nails in a row at each end.",
            "With three shafts each side of a pack takes half of T_d. With four shafts the packs take 0.3, 0.4 and 0.3 of T_d.",
            "A small moment, for example from self weight, needs the check of 6.3.2 on top.",
        ),
        sources=(en1995("C.2.2, C.3 and 6.3.2", "Equations C.5 to C.13, Table C.1 and the buckling factor."),),
        related=(
            "mechanical/J-6504",
            "mechanical/J-6506",
            "mechanical/J-6406",
            "mechanical/J-6005",
        ),
        formula=_formula,
    )
)
