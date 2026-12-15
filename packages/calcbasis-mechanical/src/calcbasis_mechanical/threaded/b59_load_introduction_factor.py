"""mechanical/B-59 — load introduction factor n of a bolted joint (VDI 2230 data)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-59"

VDI_2230_LOAD_INTRODUCTION = Source(
    title="VDI 2230 Part 1, Systematic calculation of highly stressed bolted joints: load introduction factor "
    "n for the joint types SV 1 to SV 6",
    publisher="VDI",
    year=2015,
    license_status="method_cited",
    note="Individual values entered as data; no text, figure or complete table is reproduced. All 96 values "
    "were compared with the table as published in the online help of the FVA-Workbench software (load "
    "introduction factor, VDI 2230 Part 1 table 2). Not compared with the standard itself. The one-line "
    "descriptions of the joint types are our own.",
)

L_RATIOS = (0.0, 0.1, 0.2, 0.3)  # l_A / h; the last row holds for 0.3 and above
A_RATIOS = (0.0, 0.1, 0.3, 0.5)  # a_k / h; the last column holds for 0.5 and above
# joint type: rows by l_A/h, columns by a_k/h
TABLE: dict[str, tuple[tuple[float, float, float, float], ...]] = {
    "SV1": ((0.70, 0.55, 0.30, 0.13), (0.52, 0.41, 0.22, 0.10), (0.34, 0.28, 0.16, 0.07), (0.16, 0.14, 0.12, 0.04)),
    "SV2": ((0.57, 0.46, 0.30, 0.13), (0.44, 0.36, 0.21, 0.10), (0.30, 0.25, 0.16, 0.07), (0.16, 0.14, 0.12, 0.04)),
    "SV3": ((0.44, 0.37, 0.26, 0.12), (0.35, 0.30, 0.20, 0.09), (0.26, 0.23, 0.15, 0.07), (0.16, 0.14, 0.12, 0.04)),
    "SV4": ((0.42, 0.34, 0.25, 0.12), (0.33, 0.27, 0.16, 0.08), (0.23, 0.19, 0.12, 0.06), (0.14, 0.13, 0.12, 0.03)),
    "SV5": ((0.30, 0.25, 0.22, 0.10), (0.24, 0.21, 0.15, 0.07), (0.19, 0.17, 0.12, 0.06), (0.14, 0.13, 0.10, 0.03)),
    "SV6": ((0.15, 0.14, 0.14, 0.07), (0.13, 0.12, 0.10, 0.06), (0.11, 0.11, 0.11, 0.06), (0.10, 0.10, 0.08, 0.03)),
}


def _bracket(grid: tuple[float, ...], x: float) -> tuple[int, int, float]:
    """Indices of the grid points around x and the weight of the upper one; clamped to the grid."""
    if x <= grid[0]:
        return 0, 0, 0.0
    if x >= grid[-1]:
        return len(grid) - 1, len(grid) - 1, 0.0
    upper = next(i for i, point in enumerate(grid) if point >= x)
    lower = upper - 1
    return lower, upper, (x - grid[lower]) / (grid[upper] - grid[lower])


def factor(joint_type: str, l_ratio: float, a_ratio: float) -> float:
    """n by linear interpolation in both directions; constant beyond the last row and column."""
    rows = TABLE[joint_type]
    r0, r1, wr = _bracket(L_RATIOS, l_ratio)
    c0, c1, wc = _bracket(A_RATIOS, a_ratio)
    low = rows[r0][c0] + wc * (rows[r0][c1] - rows[r0][c0])
    high = rows[r1][c0] + wc * (rows[r1][c1] - rows[r1][c0])
    return low + wr * (high - low)


def _formula(v, ctx):
    l_ratio, a_ratio = v["load_point_ratio"], v["edge_distance_ratio"]
    if l_ratio > L_RATIOS[-1] or a_ratio > A_RATIOS[-1]:
        ctx.warn(
            "beyond_table",
            "Beyond l_A/h = 0.3 or a_k/h = 0.5 the value of the last row or column is used.",
        )
    return {"load_introduction_factor": factor(v["joint_type"], l_ratio, a_ratio)}


register(
    Calculation(
        id=CALC_ID,
        name="Load introduction factor n of a bolted joint (VDI 2230 data)",
        version="1.0.1",
        summary=(
            "Looks up the load introduction factor n of a single-bolt joint by the joint types SV 1 to SV 6 of "
            "VDI 2230: the share of the clamped length that lies between the points where the working load "
            "enters the parts. n scales the load factor, so it decides how much of the working load the bolt "
            "carries. The result is the load_introduction_factor input of mechanical/B-04, B-14 and B-32."
        ),
        keywords=(
            "load introduction factor",
            "VDI 2230",
            "joint type SV",
            "load factor",
            "clamped length",
            "载荷引入系数",
            "连接类型",
            "载荷系数",
        ),
        inputs=(
            Param(
                "joint_type",
                "Joint type by where the working load enters the clamped parts along their height. SV1: at the "
                "outer surfaces of both parts (planes farthest apart, largest n). SV2: one part at its outer "
                "surface, the other in its middle region. SV3: both parts in their middle region. SV4: one part "
                "at its outer surface, the other close to the interface. SV5: one part in its middle region, "
                "the other close to the interface. SV6: both parts close to the interface (smallest n).",
                kind="choice",
                choices=tuple(TABLE),
            ),
            Param(
                "load_point_ratio",
                "l_A / h: distance of the load introduction point from the edge of the basic solid around the "
                "bolt, divided by the clamped height h. 0 when the load enters at the basic solid.",
                unit="1",
                symbol="l_A/h",
                hard_min=0.0,
            ),
            Param(
                "edge_distance_ratio",
                "a_k / h: distance between the edge of the preloaded zone and the load introduction point of "
                "the basic solid, divided by the clamped height h.",
                unit="1",
                symbol="a_k/h",
                hard_min=0.0,
            ),
        ),
        outputs=(Output("load_introduction_factor", "Load introduction factor.", "1", "n"),),
        formulas=("n from the table of the joint type, linear interpolation in l_A/h (0 to 0.3) and a_k/h (0 to 0.5)",),
        assumptions=(
            "Single-bolt joint that can be reduced to one of the six joint types.",
            "Parts of the same elastic modulus; the interface lies in the region of even pressure.",
        ),
        limitations=(
            "The joint type must be chosen by the user from the geometry. A wrong type errs in opposite "
            "directions for the bolt load and the clamp load: if in doubt, check the bolt with the larger n "
            "and the clamp load with the smaller n.",
            "Not for joints where the load enters outside the clamped parts through a lever; those need the "
            "eccentric model (mechanical/B-32) or a finite element analysis.",
            "The values were compared with the table published in the FVA-Workbench help, not with the "
            "standard itself. In that table SV 6 at l_A/h = 0.2 and a_k/h = 0.3 (0.11) is slightly above the "
            "value one row earlier (0.10); it is kept as published.",
        ),
        sources=(VDI_2230_LOAD_INTRODUCTION,),
        related=("mechanical/B-04", "mechanical/B-05", "mechanical/B-14", "mechanical/B-32"),
        formula=_formula,
    )
)
