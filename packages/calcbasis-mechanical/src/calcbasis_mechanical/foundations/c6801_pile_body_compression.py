"""mechanical/C-6801 — Compression strength of a concrete pile (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import stability
from ._gb import gb50007, jgj94, jgj406, positive, zero
from ._pile_body import SCOPE, buckling_factor, buckling_length, ring_area

CALC_ID = "mechanical/C-6801"
_FACTORS = {
    "precast": 0.85,
    "dry_bored": 0.90,
    "wet_bored": 0.70,
    "soft_ground": 0.60,
    "pipe_driven": 0.70,
    "pipe_top_jacked": 0.80,
    "pipe_embedded": 0.85,
}


def _formula(v, ctx):
    size, kind = v["pile_size"], v["pile_type"]
    round_pile = v["shape"] == "round"
    if not round_pile and v["inner_diameter"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: inner_diameter belongs to round piles.",
            hint="Leave it out for a square pile.",
        )
    area = ring_area(size, v["inner_diameter"], CALC_ID) if round_pile else size**2
    factor = v["construction_factor"] if v.get("construction_factor") is not None else _FACTORS[kind]
    concrete = factor * v["concrete_strength"] * 1000.0 * area
    steel = 0.0
    if v.get("steel_area") is not None:
        if v.get("steel_strength") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bars need steel_strength.",
                hint="Give the design strength of the bars in compression.",
            )
        if v["ties"] == "wide" or kind.startswith("pipe"):
            ctx.warn(
                "steel_ignored",
                "The bars do not count: this needs ties at 100 mm or less over the top five diameters, and a pile that is not a pipe pile (5.8.2).",
            )
        else:
            steel = 0.9 * v["steel_strength"] * v["steel_area"] / 1000.0
    result, slender = {}, 1.0
    if v["buckling"] == "check":
        for name in ("pile_length", "deformation_factor"):
            if v.get(name) is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the check for buckling needs {name}.",
                    hint="deformation_factor comes from C-6602.",
                )
        length = buckling_length(v["head"], v["base"], v["free_length"], v["pile_length"], v["deformation_factor"])
        ratio = length / size
        found = buckling_factor(ratio) if round_pile else stability(ratio)
        if found is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pile is {ratio:.4g} times as long as it is wide, past the end of Table 5.8.4-2.",
                hint="Choose a thicker pile.",
            )
        slender = found
        result = {"buckling_length": length, "slenderness": ratio}
    elif v["free_length"] > 0.0:
        ctx.warn(
            "may_buckle",
            "A pile that stands free above the ground must be checked for buckling (5.8.4). Set buckling to check.",
        )
    capacity = slender * (concrete + steel)
    if v.get("load") is not None:
        result["utilization"] = use = 100.0 * v["load"] / capacity
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of what the pile can carry.")
    return {
        "capacity": capacity,
        "construction_factor_used": factor,
        "buckling_factor": slender,
        **result,
        "area": area,
        "concrete_part": slender * concrete,
        "steel_part": slender * steel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression strength of a concrete pile (JGJ 94)",
        version="1.0.0",
        summary="Axial compression that the body of a concrete pile can carry, with the factor for the way it is built and the factor for buckling, to JGJ 94-2008, 5.8.2 to 5.8.4, and JGJ/T 406-2017, 5.2.6.",
        keywords=(
            "concrete of a pile breaks under the load",
            "will my pile break",
            "pile body strength",
            "axial compression",
            "construction factor",
            "buckling of a pile",
            "stability factor",
            "bored pile",
            "precast pile",
            "pipe pile",
            "桩身承载力",
            "轴心受压桩",
            "成桩工艺系数",
            "桩身强度验算",
            "压屈",
            "稳定系数",
            "高承台桩",
            "桩身混凝土强度",
            "JGJ 94",
            "JGJ/T 406",
        ),
        inputs=(
            Param(
                "pile_type",
                "How the pile is made. Precast; dry_bored without water or slurry; wet_bored with slurry or casing, and bored piles that push soil aside; soft_ground for cast piles that push soil aside in soft ground; pipe piles that are driven or clamped, jacked at the top, or set in a hole.",
                kind="choice",
                choices=(
                    "precast",
                    "dry_bored",
                    "wet_bored",
                    "soft_ground",
                    "pipe_driven",
                    "pipe_top_jacked",
                    "pipe_embedded",
                ),
            ),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Outer diameter, or side of a square pile.", "m", "d"),
            zero("inner_diameter", "Inner diameter of a hollow round pile.", "m", "d_1", "a solid pile"),
            positive("concrete_strength", "Design strength of the concrete in compression (C-1401).", "MPa", "f_c"),
            positive(
                "construction_factor",
                "Factor for the way the pile is made, in place of the value of the code.",
                "1",
                "ψ_0",
                False,
                hard_max=1.0,
            ),
            positive("steel_area", "Area of all bars along the pile near its head.", "mm**2", "A_s", False),
            positive("steel_strength", "Design strength of the bars in compression.", "MPa", "f_y", False),
            Param(
                "ties",
                "Ties over the top five diameters: close at 100 mm or less, or wide.",
                kind="choice",
                choices=("close", "wide"),
                default="wide",
                default_reason="the bars then do not count",
            ),
            Param(
                "buckling",
                "Whether the pile can buckle: check for piles that stand free, or that pass soil that liquefies or has less than 10 kPa of strength.",
                kind="choice",
                choices=("none", "check"),
                default="none",
                default_reason="the soil holds the pile (5.8.4)",
            ),
            zero("free_length", "Length of the pile above the ground.", "m", "l_0", "the cap lies on the ground"),
            positive("pile_length", "Length of the pile in the ground.", "m", "h", False),
            positive("deformation_factor", "Lateral deformation factor of the pile (C-6602).", "1/m", "α", False),
            Param(
                "head",
                "Head of the pile.",
                kind="choice",
                choices=("pinned", "fixed"),
                default="pinned",
                default_reason="the weaker case",
            ),
            Param(
                "base",
                "What the pile stands in: soil, or a socket in rock.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="the weaker case",
            ),
            positive("load", "Design load on the head of the pile, for a check.", "kN", "N", False),
        ),
        outputs=(
            Output("capacity", "Design strength of the pile in compression.", "kN", "N_R"),
            Output("utilization", "Load over strength.", "percent", "η"),
            Output("construction_factor_used", "Factor for the way the pile is made.", "1", "ψ_c"),
            Output("buckling_factor", "Factor for buckling.", "1", "φ"),
            Output("buckling_length", "Buckling length.", "m", "l_c"),
            Output("slenderness", "Buckling length over the width of the pile.", "1", "l_c/d"),
            Output("area", "Area of the concrete section.", "m**2", "A_ps"),
            Output("concrete_part", "Part of the concrete.", "kN", "N_c"),
            Output("steel_part", "Part of the bars.", "kN", "N_s"),
        ),
        formulas=(
            "N_R = φ·(ψ_c·f_c·A_ps + 0.9·f_y·A_s), A_s only with close ties",
            "ψ_c: precast 0.85; dry_bored 0.90; wet_bored 0.7 to 0.8; soft_ground 0.6",
            "ψ_c: pipe_driven 0.70; pipe_top_jacked 0.80; pipe_embedded 0.85",
            "round: A_ps = π·(d² − d_1²)/4; square: A_ps = d²",
            "h < 4/α: l_c = k_1·(l_0 + h); h ≥ 4/α: l_c = k_2·(l_0 + 4/α)",
            "pinned: k_1 = 1.0, k_2 = 0.7; fixed: k_1 = 0.7, k_2 = 0.5",
            "rock: pinned k_1 = k_2 = 0.7; fixed k_1 = k_2 = 0.5",
            "φ from l_c/d in Table 5.8.4-2",
            "η = N/N_R",
        ),
        assumptions=(
            "For wet_bored the code gives 0.7 to 0.8. The calculation uses 0.7. Give construction_factor when the ground does not cave in.",
            "JGJ 94 gives 0.85 for precast hollow piles. The newer JGJ/T 406 gives 0.70 to 0.85 for pipe piles, and these values are used.",
            "The buckling factor of a hollow pile is taken from the outer diameter, as for a solid pile. That is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "Only the pile itself. The soil often carries less; see C-6101.",
            "GB 50007-2011, 8.5.11, gives other factors: 0.75 for precast piles, 0.55 to 0.65 for prestressed piles and 0.6 to 0.8 for bored piles.",
            "In soil that liquefies, first lengthen l_0 and shorten h as the note to Table 5.8.4-1 says.",
            "No moment at the head. For a moment see C-6803.",
        ),
        sources=(
            jgj94(
                "5.8.2 to 5.8.4, Tables 5.8.4-1 and 5.8.4-2",
                "Strength, construction factors, buckling length and buckling factor.",
            ),
            jgj406("5.2.6", "Factors for pipe piles."),
            gb50007("8.5.11", "Other factors, named for comparison."),
        ),
        related=(
            "mechanical/C-6803",
            "mechanical/C-6602",
            "mechanical/C-6101",
            "mechanical/C-1401",
        ),
        formula=_formula,
    )
)
