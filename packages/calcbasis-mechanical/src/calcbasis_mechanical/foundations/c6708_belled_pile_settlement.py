"""mechanical/C-6708 — Settlement of a belled pile (JGJ/T 225)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import jgj225, positive, zero
from ._mass import between

CALC_ID = "mechanical/C-6708"
SCOPE = "Follows JGJ/T 225-2010, 6.2.6, for one pile."
# Table 6.2.6-1: depth over radius of the base, influence factor; Table 6.2.6-2: compression modulus in MPa, factor
DEPTH = (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 15.0)
INFLUENCE = (0.837, 0.768, 0.741, 0.702, 0.681, 0.664, 0.652, 0.641, 0.625, 0.611, 0.598, 0.565)
MODULUS = (10.0, 12.0, 15.0, 18.0, 20.0, 25.0, 28.0)
FACTOR = (1.30, 1.55, 1.87, 2.20, 2.30, 2.40, 2.50)


def _formula(v, ctx):
    d, bell, depth, length = v["shaft_diameter"], v["base_diameter"], v["depth"], v["shaft_length"]
    if bell < d * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the base is narrower than the shaft.",
            hint="base_diameter is the diameter of the bell at its foot.",
        )
    if depth < bell * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the depth is less than two radii of the base, where the table starts.",
            hint="Calculate it as a shallow footing.",
        )
    modulus = v["deformation_modulus"]
    if modulus is None:
        es = v["compression_modulus"]
        if es is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: no stiffness of the soil is given.",
                hint="Give deformation_modulus from a deep plate test, or compression_modulus from the laboratory.",
            )
        if not MODULUS[0] * (1.0 - 1e-9) <= es <= MODULUS[-1] * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table for the compression modulus goes from 10 to 28 MPa.",
                hint="Give deformation_modulus from a deep plate test.",
            )
        modulus = between(es, MODULUS, FACTOR) * es
    shaft, base = math.pi * d**2 / 4.0, math.pi * bell**2 / 4.0
    pressure = v["base_pressure"]
    if pressure is None:
        if v["load"] is None or v["soil_unit_weight"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure below the base is unknown.",
                hint="Give base_pressure, or load, pile_weight, side_resistance and soil_unit_weight.",
            )
        pressure = (v["load"] + v["pile_weight"] - math.pi * d * v["side_resistance"] * length) / base - v[
            "soil_unit_weight"
        ] * depth
        if pressure <= 0.0:
            ctx.warn(
                "no_base_load",
                "The side of the shaft carries the whole load. Nothing is left for the soil below the base.",
            )
            pressure = 0.0
    influence = between(min(2.0 * depth / bell, DEPTH[-1]), DEPTH, INFLUENCE)
    lower = bell * influence * pressure / (2.0 * modulus)
    upper = (v["added_load"] or 0.0) * length / (v["concrete_modulus"] * shaft)
    if v["added_load"] is None:
        ctx.warn("no_shortening", "added_load is not given, so the shortening of the shaft is not in the result.")
    return {
        "settlement": upper + lower,
        "shaft_shortening": upper,
        "base_settlement": lower,
        "pressure": pressure,
        "influence_factor": influence,
        "soil_modulus": modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a belled pile (JGJ/T 225)",
        version="1.0.0",
        summary="Settlement of one large bored pile with an enlarged base from the shortening of the shaft and the compression of the soil below the base, to JGJ/T 225-2010, 6.2.6.",
        keywords=(
            "大底桩沉降",
            "大底桩会沉多少",
            "pile with a wide foot sink",
            "belled pile",
            "under-reamed pile",
            "large diameter pile",
            "enlarged base",
            "pile settlement",
            "deformation modulus",
            "Mindlin",
            "扩底桩",
            "大直径扩底桩",
            "人工挖孔桩",
            "单桩沉降",
            "变形模量",
            "沉降影响系数",
            "JGJ/T 225",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "m", "d"),
            positive("base_diameter", "Diameter of the enlarged base.", "m", "D"),
            positive("shaft_length", "Length of the shaft above the bell.", "m", "L"),
            positive("depth", "Depth of the base below the ground.", "m", "l_m"),
            positive("load", "Load on the head of the pile, characteristic value.", "kN", "N_k", False),
            zero("pile_weight", "Weight of the pile.", "kN", "G_fk", "no weight of the pile"),
            zero(
                "side_resistance",
                "Mean ultimate side resistance along the shaft, characteristic value.",
                "kPa",
                "q_sk",
                "no help from the side, on the safe side",
            ),
            positive("soil_unit_weight", "Mean unit weight of the soil above the base.", "kN/m**3", "γ_0", False),
            positive(
                "base_pressure",
                "Added pressure below the base, if it is known. It replaces the four inputs above.",
                "kPa",
                "p_b",
                False,
            ),
            positive(
                "added_load",
                "Added load on the head of the pile, quasi-permanent, for the shortening of the shaft.",
                "kN",
                "Q",
                False,
            ),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            positive(
                "deformation_modulus",
                "Deformation modulus of the soil below the base, from a deep plate test.",
                "MPa",
                "E_0",
                False,
            ),
            positive(
                "compression_modulus",
                "Compression modulus of this soil from the laboratory, 100 to 200 kPa, if there is no plate test.",
                "MPa",
                "E_s",
                False,
            ),
        ),
        outputs=(
            Output("settlement", "Settlement of the pile.", "mm", "s"),
            Output("shaft_shortening", "Shortening of the shaft.", "mm", "s_1"),
            Output("base_settlement", "Settlement of the soil below the base.", "mm", "s_2"),
            Output("pressure", "Added pressure below the base.", "kPa", "p_b"),
            Output("influence_factor", "Influence factor from the depth.", "1", "I_ρ"),
            Output("soil_modulus", "Deformation modulus that is used.", "MPa", "E_0"),
        ),
        formulas=(
            "p_b = (N_k + G_fk − π·d·q_sk·L)/A_p − γ_0·l_m, A_p = π·D²/4",
            "s_1 = Q·L/(E_c·A_ps), A_ps = π·d²/4",
            "s_2 = D·I_ρ·p_b/(2·E_0)",
            "E_0 = β_0·E_s without a plate test",
            "s = s_1 + s_2",
        ),
        assumptions=(
            "The soil below the base is even to a depth of two or more base diameters.",
            "I_ρ is from Mindlin's solution with a Poisson's ratio of 0.35. Between the values of the tables a straight line is used.",
        ),
        limitations=(
            SCOPE,
            "For one pile. Neighbours closer than about three base diameters add to the settlement.",
            "The side resistance is taken in full, as the code has it. Leave it out if the shaft moves too little to use it.",
            "A soft layer below the bearing layer needs its own check (6.2.5).",
        ),
        sources=(
            jgj225(
                "6.2.6, Tables 6.2.6-1 and 6.2.6-2",
                "Settlement of a belled pile, with worked examples in the explanation.",
            ),
        ),
        related=(
            "mechanical/C-6705",
            "mechanical/C-6702",
            "mechanical/C-6709",
        ),
        formula=_formula,
    )
)
