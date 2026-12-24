"""mechanical/C-6601 — Lateral resistance of a single pile (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50330, jgj94, positive, zero
from ._lateral import deformation_factor, head_factors, working_width
from ._piles import TESTS

CALC_ID = "mechanical/C-6601"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."


def _formula(v, ctx):
    round_pile, size, ratio = v["shape"] == "round", v["pile_size"], v["steel_ratio"] / 100.0
    core = size - 2.0 * v["cover"] / 1000.0
    if core <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the cover is thicker than the pile.", hint="cover is in mm, pile_size in m."
        )
    stiffer = v["steel_modulus"] / v["concrete_modulus"] - 1.0
    if round_pile:
        modulus = math.pi * size / 32.0 * (size**2 + 2.0 * stiffer * ratio * core**2)
        area, plastic = math.pi * size**2 / 4.0, 2.0
    else:
        modulus = size / 6.0 * (size**2 + 2.0 * stiffer * ratio * core**2)
        area, plastic = size**2, 1.75
    area *= 1.0 + stiffer * ratio
    rigidity = 0.85 * v["concrete_modulus"] * 1000.0 * modulus * core / 2.0
    width = working_width(v["shape"], size)
    alpha = deformation_factor(v["soil_growth"], width, rigidity)
    reduced = alpha * v["pile_length"]
    moment, shift = head_factors(v["head"], reduced, CALC_ID)
    stiffness = alpha**3 * rigidity / shift
    by_strength = v["pile_type"] == "bored" and ratio < 0.0065 * (1.0 - 1e-9)
    use = v["load_case"]
    if by_strength:
        axial = v["head_load"] - v["head_tension"]
        strength = v["tensile_strength"] * 1000.0
        press = 1.0 + (0.5 if axial >= 0.0 else 1.0) * axial / (plastic * strength * area)
        if press <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pull on the pile cracks it before any lateral load acts.",
                hint="Give the pile more steel (0.65 % or more), or a larger section.",
            )
        bearing = 0.75 * alpha * plastic * strength * modulus / moment * (1.25 + 22.0 * ratio) * press
        bearing *= {"variable": 1.0, "permanent": 0.8, "earthquake": 1.25}[use]
    else:
        bearing = 0.75 * stiffness * v["allowed_movement"] / 1000.0
        bearing *= 0.8 if use == "permanent" else 1.0
        if use == "earthquake":
            ctx.warn(
                "no_earthquake_gain",
                "The factor 1.25 for earthquakes only belongs to the formula for the strength of the pile. It is not used here.",
            )
    result = {
        "resistance": bearing,
        "governed_by": 1.0 if by_strength else 2.0,
        "deformation_factor": alpha,
        "reduced_depth": reduced,
        "moment_factor": moment,
        "movement_factor": shift,
        "working_width": width,
        "section_modulus": modulus,
        "rigidity": rigidity,
        "movement_at_resistance": 1000.0 * bearing / stiffness,
    }
    if v.get("load") is not None:
        result["utilization"] = share = 100.0 * v["load"] / bearing
        if share > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The lateral load is {share:.4g} % of the resistance.")
    ctx.warn("tests_decide", "This is an estimate for the first design. " + TESTS)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lateral resistance of a single pile (JGJ 94)",
        version="1.0.0",
        summary="Characteristic lateral resistance of a single pile, set by its bending strength or by the movement of its head, to JGJ 94-2008, 5.7.2.",
        keywords=(
            "sideways load on one pile",
            "how much sideways load can a pile take",
            "一根桩能承受多大的水平力",
            "桩能受多大的水平力",
            "lateral load",
            "laterally loaded pile",
            "horizontal load",
            "pile head movement",
            "m method",
            "bored pile",
            "precast pile",
            "bending of a pile",
            "单桩水平承载力",
            "水平受荷桩",
            "水平荷载",
            "桩顶水平位移",
            "桩身强度控制",
            "位移控制",
            "水平推力",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "pile_type",
                "Bored pile, or precast pile. Bored piles with less than 0.65 % steel are checked for strength, all others for movement.",
                kind="choice",
                choices=("bored", "precast"),
                default="bored",
                default_reason="most piles with large lateral loads are bored",
            ),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive("pile_length", "Length of the pile in the soil.", "m", "h"),
            positive("steel_ratio", "Area of the steel over the area of the pile.", "percent", "ρ_g", hard_max=10.0),
            positive("cover", "Thickness of the concrete cover.", "mm", "c"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E_s",
                default=200000.0,
                default_reason="ribbed bars (GB/T 50010)",
            ),
            positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t"),
            positive(
                "soil_growth",
                "Growth m of the soil reaction with depth (C-6602, or Table 5.7.5 of the code). For a permanent load use 0.4 times the table value.",
                "MN/m**4",
                "m",
            ),
            Param(
                "head",
                "Head of the pile: pinned (or free), or fixed in a stiff cap.",
                kind="choice",
                choices=("pinned", "fixed"),
                default="pinned",
                default_reason="the weaker case",
            ),
            positive(
                "allowed_movement",
                "Lateral movement that the head may make at ground level.",
                "mm",
                "χ_0a",
                default=10.0,
                default_reason="JGJ 94, 5.7.2; 6 mm for structures that do not tolerate movement",
            ),
            Param(
                "load_case",
                "What causes the lateral load: mainly variable loads, permanent loads, or an earthquake.",
                kind="choice",
                choices=("variable", "permanent", "earthquake"),
                default="variable",
                default_reason="no adjustment",
            ),
            zero(
                "head_load", "Compression at the head, characteristic value.", "kN", "N_k", "no help from compression"
            ),
            zero("head_tension", "Tension at the head, characteristic value.", "kN", "T_k", "no tension"),
            positive("load", "Lateral load at the head, characteristic value, for a check.", "kN", "H_k", False),
        ),
        outputs=(
            Output("resistance", "Characteristic lateral resistance.", "kN", "R_ha"),
            Output("utilization", "Load over resistance.", "percent", "η"),
            Output(
                "governed_by", "What sets the resistance: 1 strength of the pile, 2 movement of the head.", "1", "k"
            ),
            Output("movement_at_resistance", "Movement of the head at that load.", "mm", "χ_0"),
            Output("deformation_factor", "Lateral deformation factor of the pile.", "1/m", "α"),
            Output("reduced_depth", "Length of the pile times α.", "1", "α·h"),
            Output("moment_factor", "Factor of the largest moment.", "1", "ν_M"),
            Output("movement_factor", "Factor of the head movement.", "1", "ν_x"),
            Output("working_width", "Width of the soil that works.", "m", "b_0"),
            Output("section_modulus", "Section modulus with the steel.", "m**3", "W_0"),
            Output("rigidity", "Bending stiffness of the pile.", "kN*m**2", "EI"),
        ),
        formulas=(
            "strength: R_ha = 0.75·α·γ_m·f_t·W_0/ν_M·(1.25 + 22·ρ_g)·k_N",
            "k_N = 1 + 0.5·N/(γ_m·f_t·A_n), or 1 + N/(γ_m·f_t·A_n) for tension",
            "N = N_k − T_k",
            "movement: R_ha = 0.75·α³·EI·χ_0a/ν_x",
            "round: W_0 = π·d/32·(d² + 2·(E_s/E_c − 1)·ρ_g·d_0²), γ_m = 2",
            "square: W_0 = d/6·(d² + 2·(E_s/E_c − 1)·ρ_g·d_0²), γ_m = 1.75",
            "A_n = A·(1 + (E_s/E_c − 1)·ρ_g), d_0 = d − 2·c",
            "EI = 0.85·E_c·W_0·d_0/2",
            "α = (m·b_0/EI)^0.2",
            "round: b_0 = 0.9·(1.5·d + 0.5) up to 1 m, above 0.9·(d + 1)",
            "square: b_0 = 1.5·d + 0.5 up to 1 m, above d + 1",
            "permanent load: 0.8·R_ha; earthquake: 1.25·R_ha (strength only)",
            "η = H_k/R_ha",
        ),
        assumptions=(
            "Table 5.7.2 gives ν_M and ν_x for α·h from 2.4 to 4. Between its values the calculation uses straight lines.",
            "The code names the factors 0.8 and 1.25 for its items 2 to 5. Here 0.8 also lowers the resistance by movement, on the safe side, and 1.25 does not raise it.",
            "The width b_0 is missing in the readable copy of JGJ 94. It comes from GB 50330-2013, 13.2.6, which uses the same method.",
        ),
        limitations=(
            SCOPE,
            "A single pile. For a group see 5.7.3 of the code, where the piles shade each other and the cap helps.",
            "A single row of piles, loaded across the row, counts as pinned at the head.",
            "Hand-dug piles with a concrete lining: use the diameter inside the lining.",
            "For grades 1 and 2 of the design class and large lateral loads, the code asks for lateral load tests.",
        ),
        sources=(
            jgj94("5.7.1, 5.7.2, Table 5.7.2", "Resistance by strength and by movement, and the factors of the head."),
            jgj94("Table 5.7.5, notes", "Factor 0.4 on m for permanent loads."),
            gb50330("13.2.6", "Working width of a pile in the same method."),
        ),
        related=(
            "mechanical/C-6602",
            "mechanical/C-6606",
            "mechanical/C-6612",
            "mechanical/C-6104",
        ),
        formula=_formula,
    )
)
