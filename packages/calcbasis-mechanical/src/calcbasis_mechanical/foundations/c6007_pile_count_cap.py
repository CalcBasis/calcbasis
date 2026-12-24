"""mechanical/C-6007 — Number of piles and size of the cap below a column (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, positive
from ._piles import SCOPE

CALC_ID = "mechanical/C-6007"
_MOST = 12  # piles in a row


def _formula(v, ctx):
    size, step, capacity = v["pile_size"], v["spacing"], v["pile_capacity"]
    load, turn_x, turn_y = v["load"], abs(v["moment_x"]), abs(v["moment_y"])
    if step < 2.0 * size * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the piles stand closer than two pile sizes.",
            hint="C-6004 gives the least spacing.",
        )
    k_mean, k_top = (1.25, 1.5) if v["combination"] == "earthquake" else (1.0, 1.2)
    edge = max(size, size / 2.0 + 0.15)
    least = v["least_count"]
    found = None
    for nx in range(1, _MOST + 1):
        for ny in range(1, _MOST + 1):
            count = nx * ny
            if count < least or (min(nx, ny) == 1 and max(nx, ny) > 3):
                continue
            if (nx == 1 and turn_x > 0.0) or (ny == 1 and turn_y > 0.0):
                continue
            length, width = (max((k - 1) * step + 2.0 * edge, 0.5) for k in (nx, ny))
            weight = v["fill_unit_weight"] * v["cap_depth"] * length * width
            mean = (load + weight) / count
            # moment over the section modulus of the group: rows at a spacing of step
            bend_x = 6.0 * turn_x / (step * count * (nx + 1)) if nx > 1 else 0.0
            bend_y = 6.0 * turn_y / (step * count * (ny + 1)) if ny > 1 else 0.0
            top = mean + bend_x + bend_y
            use = max(mean / k_mean, top / k_top) / capacity
            if use > 1.0 + 1e-9:
                continue
            key = (count, max(length, width), use)
            if found is None or key < (found[0], max(found[3], found[4]), found[8]):
                found = (count, nx, ny, length, width, weight, mean, top, use, mean - bend_x - bend_y)
    if found is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no group of up to {_MOST} by {_MOST} piles carries these loads.",
            hint="Use stronger piles, or place them farther apart.",
        )
    count, nx, ny, length, width, weight, mean, top, use, low = found
    if low < -1e-9 * mean:
        ctx.warn("pile_in_tension", f"A corner pile is pulled with {-low:.4g} kN. Check its uplift capacity.")
    return {
        "pile_count": float(count),
        "piles_along": float(nx),
        "piles_across": float(ny),
        "cap_length": length,
        "cap_width": width,
        "edge_distance": edge,
        "cap_weight": weight,
        "mean_load": mean,
        "max_load": top,
        "min_load": low,
        "utilization": 100.0 * use,
        "load_ratio": load / capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of piles and size of the cap below a column (JGJ 94)",
        version="1.0.0",
        summary="Finds the smallest regular group of piles that carries a column load with moments, and the length and width of its cap, to JGJ 94-2008, 5.1.1 and 4.2.1, and GB 55003-2021, 5.2.",
        keywords=(
            "number of piles",
            "几根桩",
            "多少根桩",
            "打桩",
            "pile group design",
            "pile cap size",
            "column footing on piles",
            "桩数",
            "估算桩数",
            "承台尺寸",
            "布桩",
            "柱下独立桩基",
            "承台平面",
            "JGJ 94",
        ),
        inputs=(
            positive("load", "Vertical load of the column at the ground, characteristic value.", "kN", "F_k"),
            positive("pile_capacity", "Characteristic capacity of one pile.", "kN", "R"),
            Param(
                "moment_x",
                "Moment at the underside of the cap along its length.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="no moment along the cap",
            ),
            Param(
                "moment_y",
                "Moment at the underside of the cap across its length.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="no moment across the cap",
            ),
            positive("pile_size", "Diameter of a round pile or side of a square pile.", "m", "d"),
            positive("spacing", "Distance between the pile centres in both directions.", "m", "s"),
            positive("cap_depth", "Depth of the underside of the cap below the ground.", "m", "d_c"),
            Param(
                "fill_unit_weight",
                "Mean unit weight of cap and soil, less the uplift of ground water.",
                unit="kN/m**3",
                symbol="γ_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=20.0,
                default_reason="mean of concrete and soil above the ground water",
            ),
            Param(
                "least_count",
                "Smallest number of piles that you accept.",
                symbol="n_min",
                whole=True,
                default=2.0,
                default_reason="one pile alone needs tie beams",
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "combination",
                "Combination of the loads: basic, or with an earthquake. Both use characteristic values.",
                kind="choice",
                choices=("basic", "earthquake"),
                default="basic",
                default_reason="loads without an earthquake",
            ),
        ),
        outputs=(
            Output("pile_count", "Number of piles.", "1", "n"),
            Output("piles_along", "Piles along the length of the cap.", "1", "n_x"),
            Output("piles_across", "Piles across the length of the cap.", "1", "n_y"),
            Output("cap_length", "Length of the cap.", "m", "L"),
            Output("cap_width", "Width of the cap.", "m", "B"),
            Output("edge_distance", "Distance from the outer pile centres to the edge of the cap.", "m", "a_e"),
            Output("cap_weight", "Weight of the cap and of the soil on it.", "kN", "G_k"),
            Output("mean_load", "Mean load on a pile.", "kN", "N_k"),
            Output("max_load", "Load on the corner pile that is pressed most.", "kN", "N_kmax"),
            Output("min_load", "Load on the opposite corner pile.", "kN", "N_kmin"),
            Output("utilization", "Governing load over its limit.", "percent", "η"),
            Output(
                "load_ratio", "Column load over the capacity of one pile, the first guess for the number.", "1", "n_0"
            ),
        ),
        formulas=(
            "n = n_x·n_y, the smallest n with η ≤ 1",
            "L = (n_x − 1)·s + 2·a_e, B = (n_y − 1)·s + 2·a_e, both ≥ 0.5 m",
            "a_e = max(d, d/2 + 0.15 m)",
            "G_k = γ_G·d_c·L·B, N_k = (F_k + G_k)/n",
            "N_kmax = N_k + 6·M_x/(s·n·(n_x + 1)) + 6·M_y/(s·n·(n_y + 1))",
            "η = max(N_k/R, N_kmax/(1.2·R))",
            "earthquake: η = max(N_k/(1.25·R), N_kmax/(1.5·R))",
            "n_0 = F_k/R",
        ),
        assumptions=(
            "The column stands at the centre of a rectangular grid of piles below a rigid cap.",
            "Among groups with the same number of piles the most compact one is taken. A single row is used for up to three piles only.",
        ),
        limitations=(
            SCOPE,
            "Triangles of three piles and groups with a pile in the middle, such as five piles, can be better. Check them with C-6001.",
            "The cap must still be thick enough for bending, punching and shear.",
            "The soil below the cap is not counted (JGJ 94-2008, 5.2.3 to 5.2.5).",
        ),
        sources=(
            jgj94("5.1.1, 4.2.1", "Loads on the piles; least edge distances and width of the cap."),
            gb55003("5.2.1, 5.2.2", "Limits for the mean and the largest load."),
        ),
        related=(
            "mechanical/C-6001",
            "mechanical/C-6002",
            "mechanical/C-6004",
            "mechanical/C-6101",
        ),
        formula=_formula,
    )
)
