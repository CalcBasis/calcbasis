"""mechanical/J-1101 — compressive strength of masonry (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_K, EC_SCOPE, EC_UNIT, en1996, missing, scope_error

CALC_ID = "mechanical/J-1101"


_COLUMN = ("general", "thin_layer", "light_800", "light_1300")


def _formula(v, ctx):
    unit, group, mortar = v["unit_material"], int(v["unit_group"]), v["mortar"]
    row = EC_K.get((unit, group))
    constant = row[_COLUMN.index(mortar)] if row else None
    if constant is None:
        raise scope_error(
            CALC_ID, "Table 3.3 has no value for these units with this mortar.", "Use strengths from wall tests."
        )
    if v["longitudinal_joint"] == "yes":
        if mortar != "general":
            raise scope_error(
                CALC_ID,
                "the factor for a joint along the wall holds for general purpose mortar only.",
                "Use a wall as thick as one unit.",
            )
        constant *= 0.8
    units, cement = v["unit_strength"], 0.0
    if mortar == "thin_layer":
        units = min(units, 50.0)
        strength = constant * units ** (0.7 if unit == "clay" and group in (2, 3) else 0.85)
    else:
        if v["mortar_strength"] is None:
            raise missing(CALC_ID, "this mortar needs mortar_strength.", "Give f_m, for example 5 MPa for M5.")
        if mortar == "general":
            units = min(units, 75.0)
            cement = min(v["mortar_strength"], 20.0, 2.0 * units)
        else:
            cement = min(v["mortar_strength"], 10.0)
        strength = constant * units**0.7 * cement**0.3
    return {
        "characteristic_strength": strength,
        "design_strength": strength / (v["material_factor"] or 1.0),
        "constant": constant,
        "unit_strength_used": units,
        "mortar_strength_used": cement,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressive strength of masonry (Eurocode 6)",
        version="1.0.0",
        summary="Characteristic compressive strength f_k of masonry from the strength of its units and mortar, for general purpose, thin layer and lightweight mortar.",
        keywords=(
            "masonry compressive strength",
            "characteristic strength",
            "fk",
            "thin layer mortar",
            "lightweight mortar",
            "砌体抗压强度",
            "薄灰缝",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            EC_UNIT,
            Param(
                "unit_group",
                "Group of the units by their holes, 1 (solid or few holes) to 4, from Table 3.1 or the maker.",
                kind="choice",
                choices=("1", "2", "3", "4"),
            ),
            Param(
                "mortar",
                "general, thin_layer (bed joints of 0.5 to 3 mm), light_800 (lightweight, 600 to 800 kg/m³) or light_1300 (above 800, up to 1300 kg/m³).",
                kind="choice",
                choices=("general", "thin_layer", "light_800", "light_1300"),
            ),
            Param(
                "unit_strength",
                "Normalised mean compressive strength of the units in the direction of the load.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar_strength",
                "Compressive strength of the mortar. Not needed for thin layer mortar.",
                unit="MPa",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "longitudinal_joint",
                "yes: a mortar joint runs parallel to the wall face inside the wall.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the wall is as thick as one unit",
            ),
            Param(
                "material_factor",
                "Partial factor of the masonry, to get the design strength too.",
                symbol="γ_M",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("characteristic_strength", "Characteristic compressive strength of the masonry.", "MPa", "f_k"),
            Output("design_strength", "Design strength f_k/γ_M; equal to f_k if no factor is given.", "MPa", "f_d"),
            Output("constant", "Constant K of Table 3.3, with the reduction for a joint along the wall.", "1", "K"),
            Output("unit_strength_used", "Unit strength that counts.", "MPa", "f_b,u"),
            Output("mortar_strength_used", "Mortar strength that counts; 0 for thin layer mortar.", "MPa", "f_m,u"),
        ),
        formulas=(
            "f_k = K·f_b^0.7·f_m^0.3 (general and lightweight mortar)",
            "f_k = K·f_b^0.85 (thin layer), K·f_b^0.7 (thin layer, clay groups 2 and 3)",
            "f_b ≤ 75 (general), 50 MPa (thin layer); f_m ≤ min(20, 2·f_b) (general), 10 MPa (lightweight)",
            "0.8·K with a joint along the wall; f_d = f_k/γ_M",
        ),
        assumptions=(
            "The joints are filled and the wall is built to section 8 of the code.",
            "The strength of the units varies by no more than 25 %.",
        ),
        limitations=(
            EC_SCOPE,
            "For load along the bed joints use the unit strength in that direction, and half of K for groups 2 and 3.",
            "Not for shell bedded masonry.",
            "The recommended partial factors run from 1.5 to 3.0 (2.4.3); they are an input here.",
        ),
        sources=(en1996("3.6.1.2, Table 3.3", "Equations 3.2 to 3.4, their limits and the constant K."),),
        related=(
            "mechanical/J-1103",
            "mechanical/J-2401",
            "mechanical/J-2407",
            "mechanical/J-1001",
        ),
        formula=_formula,
    )
)
