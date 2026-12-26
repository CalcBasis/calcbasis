"""mechanical/Y-1204 — specific cutting force fitted to measured forces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BME_KIENZLE, scope_error

CALC_ID = "mechanical/Y-1204"


def _formula(v, ctx):
    rows = v["tests"]
    given = [row["speed"] > 0.0 for row in rows]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input", f"{CALC_ID}: some tests have no speed.", hint="Give it in all rows or in none."
        )
    x = [math.log(row["thickness"]) for row in rows]
    y = [math.log(row["force"] / row["width"] / row["thickness"]) for row in rows]
    z = [math.log(row["speed"] / v["reference_speed"]) if all(given) else 0.0 for row in rows]
    count = float(len(rows))
    mx, my, mz = sum(x) / count, sum(y) / count, sum(z) / count
    sxx = sum((a - mx) ** 2 for a in x)
    szz = sum((c - mz) ** 2 for c in z)
    sxz = sum((a - mx) * (c - mz) for a, c in zip(x, z, strict=True))
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True))
    szy = sum((c - mz) * (b - my) for c, b in zip(z, y, strict=True))
    if sxx < 1e-8:
        raise scope_error(CALC_ID, "all tests have the same chip thickness.", "Test at least two thicknesses.")
    if szz < 1e-8:
        slope, power = sxy / sxx, 0.0
    else:
        det = sxx * szz - sxz**2
        if det < 1e-8 * sxx * szz:
            raise scope_error(
                CALC_ID, "thickness and speed changed together, so they cannot be told apart.", "Vary them separately."
            )
        slope, power = (sxy * szz - szy * sxz) / det, (szy * sxx - sxy * sxz) / det
    base = my - slope * mx - power * mz
    rest = [b - base - slope * a - power * c for a, b, c in zip(x, y, z, strict=True)]
    spread = sum((b - my) ** 2 for b in y)
    if not 0.0 < -slope < 0.9:
        ctx.warn(
            "unusual_exponent", "The exponent lies outside 0 to 0.9: check the forces, or the edge is worn or blunt."
        )
    out = {
        "unit_cutting_force": math.exp(base),
        "thickness_exponent": -slope,
        "fit_quality": 1.0 - sum(r * r for r in rest) / spread if spread > 1e-18 else 1.0,
        "largest_deviation": 100.0 * max(abs(math.expm1(r)) for r in rest),
    }
    if szz >= 1e-8:
        out["speed_exponent"] = power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific cutting force fitted to measured forces",
        version="1.0.0",
        summary="Specific cutting force at 1 mm chip thickness and its exponent from cutting tests, with an exponent of the cutting speed when the tests cover several speeds, and how well the fit holds.",
        keywords=(
            "Kienzle",
            "fit",
            "kc1.1",
            "mc",
            "cutting test",
            "regression",
            "单位切削力",
            "试验拟合",
            "回归",
            "切削试验",
        ),
        inputs=(
            Param(
                "tests",
                "Cutting tests, one row each.",
                kind="table",
                fields=(
                    Param("thickness", "Chip thickness.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "width",
                        "Width of the chip along the edge.",
                        unit="mm",
                        symbol="b",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "force",
                        "Cutting force measured.",
                        unit="N",
                        symbol="F_c",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "speed",
                        "Cutting speed; give it in all rows or in none.",
                        unit="m/min",
                        symbol="v_c",
                        required=False,
                        default=0.0,
                        default_reason="not given",
                        hard_min=0.0,
                    ),
                ),
                min_rows=2,
                max_rows=200,
            ),
            Param(
                "reference_speed",
                "Cutting speed that the specific force is given for, when the rows have speeds.",
                unit="m/min",
                symbol="v_0",
                required=False,
                default=100.0,
                default_reason="a common reference for tables",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("unit_cutting_force", "Specific cutting force at 1 mm chip thickness.", "MPa", "k_c1"),
            Output("thickness_exponent", "Exponent of the chip thickness.", "1", "m_c"),
            Output("speed_exponent", "Exponent of the cutting speed in the force.", "1", "z"),
            Output("fit_quality", "Share of the scatter of ln k_c that the fit explains (R²).", "1", "R²"),
            Output("largest_deviation", "Largest deviation of a measured force from the fit.", "percent", "e_x"),
        ),
        formulas=(
            "k_c = F_c/(b·h)",
            "ln k_c = ln k_c1 − m_c·ln h + z·ln(v_c/v_0)",
        ),
        assumptions=(
            "The deviations are of equal size in per cent, so the logarithms are fitted by least squares.",
            "The force grows in proportion to the width of the chip.",
        ),
        limitations=(
            "Valid only between the thinnest and the thickest chip tested; for chips of some hundredths of a millimetre the exponent changes.",
            "Rake angle, edge rounding and wear are part of the result.",
        ),
        sources=(BME_KIENZLE,),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-1102",
            "mechanical/Y-1304",
        ),
        formula=_formula,
    )
)
