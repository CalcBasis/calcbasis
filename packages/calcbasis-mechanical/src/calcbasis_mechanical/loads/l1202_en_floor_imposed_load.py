"""mechanical/L-1202 — imposed loads on floors by use category, EN 1991-1-1 Tables 6.2, 6.4 and 6.3.1.2(8)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-1202"
CATEGORY = {  # qk kN/m², Qk kN (recommended)
    "A_floor": (2.0, 2.0),
    "A_stairs": (2.0, 2.0),
    "A_balcony": (2.5, 2.0),
    "B": (3.0, 4.5),
    "C1": (3.0, 4.0),
    "C2": (4.0, 4.0),
    "C3": (5.0, 4.0),
    "C4": (5.0, 7.0),
    "C5": (5.0, 4.5),
    "D1": (4.0, 4.0),
    "D2": (5.0, 7.0),
    "E1": (7.5, 7.0),
}
PARTITION = (("none", 0.0, 0.0), ("up_to_1", 1.0, 0.5), ("up_to_2", 2.0, 0.8), ("up_to_3", 3.0, 1.2))


def _formula(v, ctx):
    q, big_q = CATEGORY[v["category"]]
    p = {name: add for name, _, add in PARTITION}[v["movable_partitions"]]
    out = {"distributed_load": q, "concentrated_load": big_q, "partition_allowance": p, "total_distributed": q + p}
    if p:
        ctx.warn("lateral_distribution", "The partition allowance needs a floor that distributes loads laterally "
                 "(6.3.1.2(8)); heavier partitions are designed for their position.")  # fmt: skip
    ctx.warn("separate", "qk (general effects) and Qk (local effects, on a 50 mm square) act separately.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Imposed floor loads by category (EN 1991-1-1)",
        version="1.0.0",
        summary=(
            "Recommended characteristic imposed loads qk and Qk on floors, stairs and balconies for use "
            "categories A to E1 (EN 1991-1-1 Tables 6.2 and 6.4) and the uniform allowance for movable "
            "partitions of up to 3.0 kN/m (0.5, 0.8, 1.2 kN/m², 6.3.1.2(8))."
        ),
        keywords=(
            "EN 1991-1-1",
            "imposed load",
            "use category",
            "movable partitions",
            "欧标楼面活荷载",
            "使用类别",
            "隔墙等效荷载",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "category",
                "A_floor, A_stairs, A_balcony, B, C1 to C5, D1, D2 or E1.",
                kind="choice",
                choices=tuple(CATEGORY),
            ),  # fmt: skip
            Param(
                "movable_partitions",
                "none, up_to_1, up_to_2 or up_to_3 kN/m self-weight per wall length.",
                kind="choice",
                choices=tuple(n for n, _, _ in PARTITION),
                default="none",
                default_reason="No movable partitions unless stated.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("distributed_load", "Characteristic distributed imposed load.", "kN/m^2", "q_k"),
            Output("concentrated_load", "Characteristic concentrated load.", "kN", "Q_k"),
            Output("total_distributed", "qk plus the partition allowance.", "kN/m^2", "q_k + q_p"),
            Output("partition_allowance", "Movable-partition allowance.", "kN/m^2", "q_p", intermediate=True),
        ),
        formulas=(
            "q_k, Q_k from Tables 6.2 and 6.4 (recommended values)",
            "q_p = 0.5, 0.8, 1.2 kN/m² for partitions ≤ 1, ≤ 2, ≤ 3 kN/m",
        ),  # fmt: skip
        assumptions=("Recommended values; check the National Annex of the country.",),
        limitations=("Category E2 (industrial use), forklifts (L-1215) and vehicles (L-1214) are separate.",),
        sources=(
            en1991_1_1(
                "6.3.1.2, Table 6.2; 6.3.2.2, Table 6.4; 6.3.1.2(8)",
                "qk/Qk: A floors 2.0/2.0, stairs 2.0/2.0, balconies 2.5/2.0; B 3.0/4.5; C1 3.0/4.0; C2 "
                "4.0/4.0; C3 5.0/4.0; C4 5.0/7.0; C5 5.0/4.5; D1 4.0/4.0; D2 5.0/7.0; E1 7.5/7.0; movable "
                "partitions ≤ 1.0, ≤ 2.0, ≤ 3.0 kN/m: 0.5, 0.8, 1.2 kN/m². Read from a public PDF copy.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1206",),
        formula=_formula,
    )
)
