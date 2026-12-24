"""mechanical/C-6507 — Piles against flotation (JGJ 476)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, jgj476, not_negative, positive
from ._piles import SOIL_VALUES, TESTS, profile

CALC_ID = "mechanical/C-6507"
SCOPE = "Follows JGJ 476-2019, 7.6, as far as its text can be read, with JGJ 94-2008, 5.4.5, for the block of soil."


def _formula(v, ctx):
    d, rows, sx, sy = v["pile_size"], v["layers"], v["spacing_x"], v["spacing_y"]
    length = sum(r["thickness"] for r in rows)
    ultimate = (
        math.pi
        * d
        * sum(r["uplift_factor"] * r["liquefaction_factor"] * r["side_resistance"] * r["thickness"] for r in rows)
    )
    if ultimate <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all side resistances are zero.",
            hint="Give the side resistance of the layers.",
        )
    capacity = ultimate / 2.0
    need = (4.0 if v["pile_kind"] == "displacement" else 3.0) * d
    if min(sx, sy) < need * (1.0 - 1e-9):
        ctx.warn("too_close", f"The piles stand {min(sx, sy):g} m apart, but need {need:.4g} m (7.6.3).")
    load = v["net_uplift"] * sx * sy
    weight = v["soil_unit_weight"] * sx * sy * length
    use_pile, use_soil = 100.0 * load / capacity, 100.0 * load / weight
    if max(use_pile, use_soil) > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The governing check reaches {max(use_pile, use_soil):.4g} %.")
    result = {}
    pull, steel, bore = v.get("design_load"), v.get("steel_strength"), v.get("bore_diameter")
    if pull is None and (steel is not None or bore is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the steel and the core need design_load.",
            hint="Give the design uplift load on one pile.",
        )
    if steel is not None:
        result["steel_area"] = pull * 1000.0 / steel
    if bore is not None:
        if bore >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bore is not smaller than the pile.",
                hint="Check bore_diameter and pile_size.",
            )
        result["core_length"] = max(pull / (v["core_bond"] * math.pi * bore), 3.0)
    return {
        "capacity": capacity,
        "ultimate_resistance": ultimate,
        "pile_load": load,
        "utilization": max(use_pile, use_soil),
        "pile_utilization": use_pile,
        "soil_utilization": use_soil,
        "largest_area": capacity / v["net_uplift"],
        "soil_weight": weight,
        "least_spacing": need,
        **result,
        "length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Piles against flotation (JGJ 476)",
        version="1.0.0",
        summary="Uplift resistance of a pile that holds down a basement against ground water, the load on it from its spacing, the soil that it can lift, and the steel in it, to JGJ 476-2019, 7.6.",
        keywords=(
            "anti-flotation pile",
            "uplift pile",
            "basement",
            "buoyancy",
            "tension pile",
            "ground water",
            "抗浮桩",
            "抗浮要打多少桩",
            "抗浮锚固",
            "地下室抗浮",
            "抗拔系数",
            "桩间距",
            "填芯混凝土",
            "上浮",
            "JGJ 476",
        ),
        inputs=(
            Param(
                "pile_kind",
                "How the pile is made: bored, or displacement (driven or jacked precast piles).",
                kind="choice",
                choices=("bored", "displacement"),
                default="bored",
                default_reason="bored piles are the usual choice",
            ),
            positive("pile_size", "Diameter of the pile.", "m", "d"),
            profile(
                not_negative(
                    "side_resistance", "Characteristic side resistance (bond strength) of the soil.", "kPa", "q_si"
                ),
                positive(
                    "uplift_factor",
                    "Uplift factor, for example of JGJ 94-2008, Table 5.4.6-2.",
                    "1",
                    "λ_i",
                    hard_max=1.0,
                ),
                not_negative(
                    "liquefaction_factor",
                    "Factor for soil that liquefies. 1 for all other soil.",
                    "1",
                    "ψ_i",
                    hard_max=1.0,
                ),
                reach="from the head of the pile down to its toe",
            ),
            positive(
                "net_uplift",
                "Uplift of the ground water per area that the building does not hold down, characteristic value.",
                "kPa",
                "p_f",
            ),
            positive("spacing_x", "Distance of the piles along x.", "m", "s_x"),
            positive("spacing_y", "Distance of the piles along y.", "m", "s_y"),
            positive("soil_unit_weight", "Mean buoyant unit weight of the soil between the piles.", "kN/m**3", "γ_s"),
            positive("design_load", "Design uplift load on one pile, for the steel and the core.", "kN", "N", False),
            positive("steel_strength", "Design strength of the bars.", "MPa", "f_y", False),
            positive(
                "bore_diameter",
                "Inner diameter of a hollow pile that gets a concrete core at its head.",
                "m",
                "d_1",
                False,
            ),
            positive(
                "core_bond",
                "Design bond strength between the core and the wall of the pile.",
                "kPa",
                "f_n",
                default=300.0,
                default_reason="JGJ 476-2019, 7.6.4, for a core of more than C30",
            ),
        ),
        outputs=(
            Output("capacity", "Characteristic uplift capacity of one pile.", "kN", "Q_tk"),
            Output("ultimate_resistance", "Ultimate uplift resistance.", "kN", "Q_uk"),
            Output("pile_load", "Uplift load on one pile.", "kN", "N_k"),
            Output("utilization", "Governing check.", "percent", "η"),
            Output("pile_utilization", "Load over the capacity of the pile.", "percent", "η_1"),
            Output("soil_utilization", "Load over the weight of the soil that belongs to the pile.", "percent", "η_2"),
            Output("largest_area", "Largest area that one pile can hold down.", "m**2", "A_m"),
            Output("soil_weight", "Weight of the soil that belongs to one pile.", "kN", "G_g"),
            Output("least_spacing", "Least distance between the piles.", "m", "s_min"),
            Output("steel_area", "Area of the bars in the pile.", "mm**2", "A_s"),
            Output("core_length", "Length of the concrete core.", "m", "H"),
            Output("length", "Length of the pile.", "m", "l"),
        ),
        formulas=(
            "Q_tk = Q_uk/2, Q_uk = π·d·Σ λ_i·ψ_i·q_si·l_i",
            "N_k = p_f·s_x·s_y, A_m = Q_tk/p_f",
            "G_g = γ_s·s_x·s_y·l",
            "η = max(η_1, η_2), η_1 = N_k/Q_tk, η_2 = N_k/G_g",
            "bored: s_min = 3·d; displacement: s_min = 4·d",
            "A_s = N/f_y",
            "H = N/(f_n·π·d_1) ≥ 3 m",
        ),
        assumptions=(
            "The piles stand in a regular grid below a large base slab, and each holds down its own part of the slab.",
            "For the block of soil only its weight counts, because the inner piles of a large field have no outer sides.",
        ),
        limitations=(
            SCOPE,
            "The formula of 7.6.5 for a group with outer sides and Tables 7.6.5-1 to 7.6.5-3 are missing in the copy that could be read. The check of the block follows JGJ 94-2008, 5.4.5. C-6503 adds the friction of the outer sides.",
            TESTS,
            SOIL_VALUES,
            "The weight of the pile is not counted.",
            "The crack width often decides the steel, not its strength. Check it for the environment of the pile (7.6.9).",
        ),
        sources=(
            jgj476("7.6.3 to 7.6.5, 7.6.7", "Spacing, core, uplift resistance and characteristic value."),
            jgj94("5.4.5, 5.4.6", "Block of soil and uplift factors."),
        ),
        related=(
            "mechanical/C-5404",
            "mechanical/C-6503",
            "mechanical/C-5407",
            "mechanical/C-1412",
        ),
        formula=_formula,
    )
)
