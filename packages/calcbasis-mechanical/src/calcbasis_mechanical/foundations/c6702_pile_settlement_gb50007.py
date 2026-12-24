"""mechanical/C-6702 — Settlement of a pile group (GB 50007, Appendix R)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj94, positive
from ._ground import _between as between
from ._ground import by_layers, corner
from ._mindlin import pile, rising_shaft, tip

CALC_ID = "mechanical/C-6702"

_FACTORS = {
    "block": ((15.0, 25.0, 35.0, 45.0), (0.5, 0.4, 0.35, 0.25)),
    "mindlin": ((15.0, 25.0, 35.0, 40.0), (1.0, 0.8, 0.6, 0.3)),
}


def _formula(v, ctx):
    method, load, length = v["method"], v["added_load"], v["pile_length"]
    needs = {"block": ("group_length", "group_width"), "mindlin": ("piles", "pile_diameter", "tip_share")}[method]
    lost = [n for n in needs if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the method {method} also needs {', '.join(lost)}.",
            hint="Give them, or choose the other method.",
        )
    if method == "block":
        spread = 2.0 * length * math.tan(math.radians(v["friction_angle"] / 4.0))
        a, b = v["group_length"] + spread, v["group_width"] + spread
        pressure = load / (a * b)
        result = {"block_length": a, "block_width": b, "block_pressure": pressure}
        scale = min(a, b) / 2.0

        def stress(z):
            return 4.0 * pressure * corner(a / 2.0, b / 2.0, z)

    else:
        radius, share, nu = v["pile_diameter"] / 2.0, v["tip_share"], v["poisson"]
        if length < 10.0 * radius:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pile is shorter than 5 diameters.",
                hint="Treat the group as a deep block.",
            )
        rows = v["piles"]
        count, size = len(rows), radius / length
        px = v["point_x"] if v["point_x"] is not None else sum(r["x"] for r in rows) / count
        py = v["point_y"] if v["point_y"] is not None else sum(r["y"] for r in rows) / count
        away = [math.hypot(r["x"] - px, r["y"] - py) for r in rows]
        away = [r if r > 1e-6 * radius else 0.0 for r in away]
        unit = load / count / length**2
        result = {"pile_load": load / count, "nearest_pile": min(away)}
        scale = radius if min(away) < 6.0 * radius else min(away) / 2.0

        def stress(z):
            m, total = 1.0 + z / length, 0.0
            for r in away:
                n = r / length
                if n >= 6.0 * size:
                    base, shaft = tip(m, n, nu), rising_shaft(m, n, nu)
                else:
                    base, _, shaft = pile(m, n, size, nu, 6 if n >= 2.0 * size else None)
                total += share * base + (1.0 - share) * shaft
            return unit * total

    found = by_layers(stress, v["layers"], scale, 0.0)
    factor = v["experience_factor"]
    if factor is None:
        factor = between(found["modulus"], *_FACTORS[method])
    lowest = stress(found["depth"])
    own = v["tip_stress"] + sum(r["thickness"] * r["unit_weight"] for r in v["layers"])
    if lowest > 0.2 * own * (1.0 + 1e-6):
        ctx.warn(
            "too_shallow",
            f"At the lowest layer the added stress is still {100.0 * lowest / own:.3g} % of the weight of the soil. Add deeper layers.",
        )
    return {
        "settlement": factor * found["settlement"],
        "raw_settlement": found["settlement"],
        "experience_factor_used": factor,
        "mean_modulus": found["modulus"],
        "depth": found["depth"],
        "lowest_stress": lowest,
        "stress_ratio": 100.0 * lowest / own,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a pile group (GB 50007, Appendix R)",
        version="1.0.0",
        summary="Final settlement of a pile group by layers below the tips, with the group as a deep block or with the Mindlin stress of every pile, to GB 50007-2011, 8.5.15 and Appendix R.",
        keywords=(
            "桩基础建筑最终沉降",
            "桩基础建筑会沉多少",
            "building on piles settles",
            "pile group settlement",
            "deep block method",
            "equivalent footing",
            "Mindlin settlement",
            "Geddes",
            "pile foundation settlement",
            "实体深基础",
            "明德林应力公式",
            "桩基沉降",
            "群桩沉降",
            "桩基沉降计算经验系数",
            "附录R",
            "GB 50007",
        ),
        inputs=(
            Param(
                "method",
                "block: the group as a deep footing at the level of the tips. mindlin: stresses from the tip and the shaft of every pile.",
                kind="choice",
                choices=("block", "mindlin"),
            ),
            positive(
                "added_load",
                "Quasi-permanent load of the group, less the weight of the soil that was dug out.",
                "kN",
                "Q_0",
            ),
            positive("pile_length", "Length of the piles.", "m", "l"),
            positive(
                "group_length",
                "block: long side of the rectangle around the outer edges of the piles.",
                "m",
                "a_0",
                False,
            ),
            positive("group_width", "block: short side of this rectangle.", "m", "b_0", False),
            Param(
                "friction_angle",
                "block: mean friction angle of the soil along the piles; the load spreads by a quarter of it. Give 0 for a block without spread.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="no spread gives the higher pressure",
            ),
            Param(
                "piles",
                "mindlin: places of the pile axes.",
                kind="table",
                min_rows=1,
                max_rows=100,
                required=False,
                fields=(
                    Param("x", "Place of the axis.", unit="m", symbol="x_i"),
                    Param("y", "Place of the axis.", unit="m", symbol="y_i"),
                ),
            ),
            positive(
                "pile_diameter",
                "mindlin: diameter of the piles; for a square pile the diameter of a circle of the same area.",
                "m",
                "d",
                False,
            ),
            Param(
                "tip_share",
                "mindlin: part of the load that the tip carries, from local measurements.",
                unit="1",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "poisson",
                "mindlin: Poisson's ratio of the soil.",
                unit="1",
                symbol="ν",
                default=0.35,
                default_reason="the usual value for settlement of piles; the tables of JGJ 94 use it too",
                hard_min=0.0,
                hard_max=0.499,
            ),
            Param(
                "point_x",
                "mindlin: place where the settlement is wanted. Without it, the middle of the group.",
                unit="m",
                symbol="x_p",
                required=False,
            ),
            Param(
                "point_y",
                "mindlin: place where the settlement is wanted. Without it, the middle of the group.",
                unit="m",
                symbol="y_p",
                required=False,
            ),
            positive("tip_stress", "Stress from the own weight of the soil at the pile tips.", "kPa", "σ_c0"),
            Param(
                "layers",
                "Soil layers below the pile tips, down to the depth of the calculation.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="m", symbol="h_i", hard_min=0.0),
                    Param(
                        "modulus",
                        "Compression modulus for the pressure range from the own weight to the full stress.",
                        unit="MPa",
                        symbol="E_si",
                        hard_min=0.0,
                    ),
                    Param(
                        "unit_weight",
                        "Unit weight, buoyant below the water table.",
                        unit="kN/m**3",
                        symbol="γ_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive(
                "experience_factor",
                "Experience factor of the region. Without it, from the tables of the code.",
                "1",
                "ψ_p",
                False,
            ),
        ),
        outputs=(
            Output("settlement", "Final settlement.", "mm", "s"),
            Output("raw_settlement", "Settlement before the experience factor.", "mm", "s_0"),
            Output("experience_factor_used", "Experience factor that was used.", "1", "ψ"),
            Output("mean_modulus", "Mean modulus, weighted with the stress.", "MPa", "E_sm"),
            Output("depth", "Depth of the calculation below the tips.", "m", "z_n"),
            Output("lowest_stress", "Added stress at this depth.", "kPa", "σ_n"),
            Output("stress_ratio", "This stress over the own weight of the soil.", "percent", "r_σ"),
            Output("block_length", "Long side of the block at the tips.", "m", "a"),
            Output("block_width", "Short side of the block at the tips.", "m", "b"),
            Output("block_pressure", "Added pressure below the block.", "kPa", "p_0"),
            Output("pile_load", "Added load of a pile.", "kN", "Q"),
            Output("nearest_pile", "Distance from the point to the nearest pile axis.", "m", "r_1"),
        ),
        formulas=(
            "s = ψ·s_0, s_0 = Σ ∫ σ_z dz/E_si",
            "block: a = a_0 + 2·l·tan(φ/4), b = b_0 + 2·l·tan(φ/4)",
            "block: p_0 = Q_0/(a·b), σ_z = 4·p_0·K_c(a/2, b/2, z)",
            "mindlin: σ_z = Q/l²·Σ (α·I_p + (1 − α)·I_s2)",
            "block: ψ = 0.5, 0.4, 0.35, 0.25 for E_sm = 15, 25, 35, 45 MPa",
            "mindlin: ψ = 1.0, 0.8, 0.6, 0.3 for E_sm = 15, 25, 35, 40 MPa",
        ),
        assumptions=(
            "Both methods give the settlement of one point: the middle of the block, or the chosen point.",
            "mindlin: the shaft resistance grows with the depth (R.0.4, item 4). A pile that is nearer than 3 diameters counts with its real width; the code uses a point load, which has no finite value on the axis of a pile.",
            "Between the values of the tables for ψ straight lines are used.",
            "The layers should reach down until the added stress is 20 % of the own weight. Appendix R names no depth; this rule comes from JGJ 94, 5.5.8.",
        ),
        limitations=(
            SCOPE,
            "The tables for ψ come from settlement records of soft ground. Local records come first.",
            "The shortening of the piles is not included, see mechanical/C-6705.",
        ),
        sources=(
            gb50007("8.5.15 and Appendix R", "Both methods, factors and the shape of the block."),
            jgj94("5.5.8", "Depth of the calculation."),
        ),
        related=(
            "mechanical/C-6701",
            "mechanical/C-1310",
            "mechanical/C-6705",
            "mechanical/C-6709",
        ),
        formula=_formula,
    )
)
