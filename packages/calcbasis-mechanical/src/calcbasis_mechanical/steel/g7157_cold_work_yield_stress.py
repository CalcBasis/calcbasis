"""mechanical/G-7157 — average yield stress of a cold-formed section with the work of forming, AISI S100-16 A3.3.2."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100

CALC_ID = "mechanical/G-7157"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, fu, t = v["virgin_yield"], v["virgin_tensile"], v["thickness"]
    ratio, bend = fu / fy, v["bend_radius"] / t
    if ratio < 1.2 * (1 - 1e-9) or bend > 7.0 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: F_uv/F_yv = {ratio:.3f} must be at least 1.2 and R/t = {bend:.2f} at most 7. No result is returned.",
            hint="Use the yield stress of the sheet, or tests.",
        )
    corner = v["corners"] * v["bend_angle"] / 180.0 * pi * (v["bend_radius"] + t / 2.0) * t
    share = corner / v["area"]
    if share > 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corners have more area than the section. No result is returned.",
            hint="Check the number of corners and the area.",
        )
    factor = 3.69 * ratio - 0.819 * ratio**2 - 1.79
    exponent = 0.192 * ratio - 0.068
    corners = factor * fy / bend**exponent
    flats = v["flat_yield"] if v["flat_yield"] is not None else fy
    mean = share * corners + (1.0 - share) * flats
    if mean > fu:
        ctx.warn("capped", "The average is limited to the tensile strength of the sheet.")
    average = min(mean, fu)
    return {
        "average_yield": average,
        "increase": average / fy,
        "corner_yield": corners,
        "corner_area": corner,
        "corner_share": share,
        "corner_factor": factor,
        "exponent": exponent,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Yield stress increase from cold work of forming (AISI S100)",
        version="1.0.0",
        summary=(
            "Average yield stress of a cold-formed section or flange, from the yield stress and the tensile strength of the "
            "sheet, the bend radius and the share of the corners in the area."
        ),
        keywords=(
            "cold work of forming yield stress increase",
            "average yield stress corners cold-formed section",
            "corner yield strength R/t AISI S100 A3.3.2",
            "Fya Fyc virgin steel",
            "冷弯效应 屈服强度 提高 冷弯型钢",
            "转角 屈服强度 平均屈服强度 AISI S100",
            "冷作硬化 薄壁型钢 强度 美标",
        ),
        inputs=(
            Param("virgin_yield", "Yield stress of the sheet before forming.", unit="MPa", symbol="F_yv", **_POS),
            Param("virgin_tensile", "Tensile strength of the sheet before forming.", unit="MPa", symbol="F_uv", **_POS),
            Param("thickness", "Thickness.", unit="mm", symbol="t", **_POS),
            Param("bend_radius", "Inside bend radius.", unit="mm", symbol="R", **_POS),
            Param("corners", "Number of corners in the area used.", unit="1", symbol="n", whole=True, hard_min=1.0),
            Param(
                "bend_angle",
                "Angle through which each corner is bent.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="Right-angled bends.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
            ),
            Param(
                "area",
                "Area of the full section for compression or tension, of the controlling flange for bending.",
                unit="mm^2",
                symbol="A",
                **_POS,
            ),
            Param(
                "flat_yield",
                "Yield stress of the flat parts from tests. Left out: that of the sheet.",
                unit="MPa",
                symbol="F_yf",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("average_yield", "Average yield stress for design.", "MPa", "F_ya"),
            Output("increase", "Average over yield stress of the sheet.", "1", "F_ya/F_yv"),
            Output("corner_yield", "Yield stress of the corners.", "MPa", "F_yc"),
            Output("corner_area", "Area of the corners.", "mm^2", "A_c", intermediate=True),
            Output("corner_share", "Share of the corners.", "1", "C", intermediate=True),
            Output("corner_factor", "Factor for the corners.", "1", "B_c", intermediate=True),
            Output("exponent", "Exponent for the bend radius.", "1", "m", intermediate=True),
        ),
        formulas=(
            "F_ya = C·F_yc + (1 − C)·F_yf ≤ F_uv",
            "F_yc = B_c·F_yv/(R/t)^m, R/t ≤ 7, F_uv/F_yv ≥ 1.2",
            "B_c = 3.69·(F_uv/F_yv) − 0.819·(F_uv/F_yv)² − 1.79",
            "m = 0.192·(F_uv/F_yv) − 0.068",
            "C = A_c/A, A_c = n·(θ/180°)·π·(R + t/2)·t",
        ),
        assumptions=(
            "All corners have the same radius and angle.",
            "F_yv and F_uv are the values specified for the sheet, or measured on it.",
        ),
        limitations=(
            "Only for sections without a strength reduction from local or distortional buckling at the yield stress.",
            "Not together with the inelastic reserve in bending. Welding can undo the gain and needs tests.",
        ),
        sources=(s100("A3.3.1, A3.3.2"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7154"),
        formula=_formula,
    )
)
