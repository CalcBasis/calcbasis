"""mechanical/Y-4107 — total allowance and size of the blank."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CHAIN, scope_error

CALC_ID = "mechanical/Y-4107"


def _formula(v, ctx):
    stock = [o["allowance"] for o in v["operations"]]
    spread = [o["tolerance"] for o in v["operations"]]
    before = [v["blank_less"], *spread[:-1]]
    least = [z - t for z, t in zip(stock, before, strict=True)]
    most = [z + t for z, t in zip(stock, spread, strict=True)]
    most[0] += v["blank_more"]
    sign = 1.0 if v["kind"] == "outside" else -1.0
    blank = v["finished_size"] + sign * sum(stock)
    if blank < 0.0:
        raise scope_error(CALC_ID, "the allowances are larger than the hole.", "Start from a solid blank.")
    worst = least.index(min(least))
    if least[worst] <= 0.0:
        ctx.warn(
            "allowance_used_up", "One operation may find no stock: raise its allowance or tighten the size before it."
        )
    return {
        "blank_size": blank,
        "total_allowance": sum(stock),
        "least_allowance": least[worst],
        "least_operation": worst + 1,
        "first_largest": most[0],
        "last_least": least[-1],
        "last_largest": most[-1],
        "size_before_last": v["finished_size"] + sign * stock[-1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Total allowance and size of the blank",
        version="1.0.0",
        summary="Size after each operation and size of the blank from the allowances of all operations, with the smallest and largest depth that each operation can meet from the tolerances.",
        keywords=(
            "machining allowance",
            "blank size",
            "stock",
            "operations",
            "minimum allowance",
            "加工余量",
            "毛坯尺寸",
            "工序余量",
            "最小余量",
        ),
        inputs=(
            Param(
                "kind",
                "Outside size, which gets smaller, or inside size, which gets larger.",
                kind="choice",
                choices=("outside", "inside"),
            ),
            Param(
                "finished_size",
                "Finished size at its material limit: the largest shaft, the smallest hole.",
                unit="mm",
                symbol="L_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "operations",
                "Operations in the order of the work, the finishing one last.",
                kind="table",
                fields=(
                    Param(
                        "allowance",
                        "Nominal allowance on the size.",
                        unit="mm",
                        symbol="Z_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "tolerance",
                        "Tolerance of the size after this operation, into the material.",
                        unit="mm",
                        symbol="T_i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param("blank_less", "Deviation of the blank towards less stock.", unit="mm", symbol="e_1", hard_min=0.0),
            Param("blank_more", "Deviation of the blank towards more stock.", unit="mm", symbol="e_2", hard_min=0.0),
        ),
        outputs=(
            Output("blank_size", "Nominal size of the blank.", "mm", "L_b"),
            Output("total_allowance", "Sum of the allowances.", "mm", "Z"),
            Output("least_allowance", "Smallest allowance that any operation can meet.", "mm", "Z_n"),
            Output("least_operation", "Number of this operation.", "1", "i_n"),
            Output("first_largest", "Largest allowance of the first operation.", "mm", "Z_x1"),
            Output("last_least", "Smallest allowance of the last operation.", "mm", "Z_nk"),
            Output("last_largest", "Largest allowance of the last operation.", "mm", "Z_xk"),
            Output("size_before_last", "Size before the last operation, at its material limit.", "mm", "L_1"),
        ),
        formulas=(
            "L_b = L_0 ± Σ Z_i",
            "Z_i,min = Z_i − T_(i−1), Z_1,min = Z_1 − e_1",
            "Z_i,max = Z_i + T_i, Z_1,max = Z_1 + e_2 + T_1",
        ),
        assumptions=(
            "Every size has its nominal value at the material limit and its tolerance into the material.",
            "The allowances are on the size, so on the diameter for round parts.",
        ),
        limitations=(
            "Errors of position and form of the blank and of clamping use up part of the smallest allowance.",
            "The allowances themselves are inputs: take them from your own practice or a standard.",
        ),
        sources=(CHAIN,),
        related=(
            "mechanical/Y-4106",
            "mechanical/Y-4103",
        ),
        formula=_formula,
    )
)
