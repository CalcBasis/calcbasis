"""mechanical/G-7120 — screw connection of thin steel sheets, AISI S100-16 J4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7120"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SCREW = (0.50, 3.00, 0.40)
PULL_OVER = (0.65, 2.35, 0.55)
PULL_OUT = (0.60, 2.55, 0.50)


def sheet_shear(t1: float, t2: float, d: float, fu1: float, fu2: float) -> float:
    """P_nv of J4.3.1 in N."""
    bearing = min(2.7 * t1 * d * fu1, 2.7 * t2 * d * fu2)
    tilting = min(4.2 * math.sqrt(t2**3 * d) * fu2, bearing)
    ratio = t2 / t1
    if ratio <= 1.0:
        return tilting
    if ratio >= 2.5:
        return bearing
    return tilting + (bearing - tilting) * (ratio - 1.0) / 1.5


def _interaction(v, ctx, shear, tension):
    """Utilisations of J4.5.1 and J4.5.2 inside their limits of validity."""
    t1, t2, d, fu1, fu2 = v["head_side_thickness"], v["far_side_thickness"], v["diameter"], *_strengths(v)
    dw, basis, out = _head(v), v["design_basis"], {}
    if v["pull_over_eccentric"] == "yes":
        over = 0.5
    else:
        over = 1.0
    if 0.724 <= t1 <= 1.13 and dw <= 19.1 and fu1 <= 483.0 and t2 / t1 >= 2.5:
        total = shear / (2.7 * t1 * d * fu1) + 0.71 * tension / (over * 1.5 * t1 * dw * fu1)
        out["shear_pull_over_utilisation"] = total / available(1.10, basis, PULL_OVER)
    else:
        ctx.warn(
            "pull_over_interaction",
            "The limits of J4.5.1 are not met, so shear with pull-over has no interaction check here. Use tests.",
        )
    if 0.754 <= t2 <= 1.84 and fu2 <= 834.0:
        total = shear / (4.2 * math.sqrt(t2**3 * d) * fu2) + tension / (0.85 * _depth(v) * d * fu2)
        out["shear_pull_out_utilisation"] = total / available(1.15, basis, PULL_OUT)
    else:
        ctx.warn(
            "pull_out_interaction",
            "The limits of J4.5.2 are not met, so shear with pull-out has no interaction check here. Use tests.",
        )
    if v["screw_shear_strength"] is not None and v["screw_tension_strength"] is not None:
        total = shear / v["screw_shear_strength"] + tension / v["screw_tension_strength"]
        out["screw_interaction_utilisation"] = total / available(1.3, basis, SCREW)
    return out


def _strengths(v):
    return v["head_side_strength"], v["far_side_strength"]


def _depth(v):
    depth = v["penetration"]
    return v["far_side_thickness"] if depth is None else min(depth, v["far_side_thickness"])


def _head(v):
    """Larger of the head and washer diameters."""
    return max(v["head_diameter"], v["washer_diameter"] or 0.0)


def _pull_over_diameter(v):
    dh, dw, tw = v["head_diameter"], v["washer_diameter"], v["washer_thickness"]
    if (dw is None) != (tw is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: washer_diameter and washer_thickness are needed together. No result is returned.",
            hint="Leave both out for a screw without a separate washer.",
        )
    if dw is None:
        return min(dh, 19.1)
    if dw < dh:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: washer_diameter is below head_diameter. No result is returned.",
            hint="A washer under the head is wider than the head.",
        )
    return min(dh + 2.0 * tw + v["head_side_thickness"], dw)


def _formula(v, ctx):
    t1, t2, d, basis = v["head_side_thickness"], v["far_side_thickness"], v["diameter"], v["design_basis"]
    fu1, fu2 = _strengths(v)
    shear, tension = v["shear_force"] * 1e3, v["tension_force"] * 1e3
    pnv = sheet_shear(t1, t2, d, fu1, fu2)
    pnot = 0.85 * _depth(v) * d * fu2
    dw = _pull_over_diameter(v)
    pnov = 1.5 * t1 * dw * fu1 * (0.5 if v["pull_over_eccentric"] == "yes" else 1.0)
    shears, tensions = [pnv], [pnot, pnov]
    if v["screw_shear_strength"] is not None:
        shears.append(v["screw_shear_strength"])
    if v["screw_tension_strength"] is not None:
        tensions.append(v["screw_tension_strength"])
    if (shear > 0.0 and len(shears) == 1) or (tension > 0.0 and len(tensions) == 2):
        ctx.warn(
            "screw_not_checked",
            "The strength of the screw itself, from its maker, is not given. It can be lower than that of the sheets.",
        )
    if tension > 0.0 and _head(v) < 7.94:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a screw in tension needs a head or washer of at least 7.94 mm. No result is returned.",
            hint="Use a larger head or a washer.",
        )
    va, ta = available(min(shears), basis, SCREW), available(min(tensions), basis, SCREW)
    out = {
        "available_shear": va / 1e3,
        "available_tension": ta / 1e3,
        "sheet_shear": pnv / 1e3,
        "pull_out": pnot / 1e3,
        "pull_over": pnov / 1e3,
        "pull_over_diameter": dw,
        "least_spacing": 3.0 * d,
        "least_edge_distance": 1.5 * d,
        "shear_utilisation": shear / va,
        "tension_utilisation": tension / ta,
    }
    use = [shear / va, tension / ta]
    if shear > 0.0 and tension > 0.0:
        combined = _interaction(v, ctx, shear, tension)
        out |= combined
        use += combined.values()
    out["utilisation"] = max(use)
    if max(use) > 1.0 and not math.isclose(max(use), 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The largest utilisation is {max(use):.2f}. The screw is not strong enough.")
    return out


_SHEET = {"unit": "mm", "hard_min": 0.2, "hard_max": 12.7}
_FU = {"unit": "MPa", "hard_min": 200.0, "hard_max": 834.0}


register(
    Calculation(
        id=CALC_ID,
        name="Screw connection of thin steel sheets (AISI S100)",
        version="1.0.0",
        summary=(
            "Shear, pull-out and pull-over strength per screw of a steel-to-steel connection by AISI S100-16 J4, with "
            "combined shear and tension."
        ),
        keywords=(
            "AISI S100 screw connection",
            "self-drilling screw shear strength",
            "screw pull-out strength sheet",
            "screw pull-over strength washer",
            "tilting and bearing 4.2 sqrt t2^3 d Fu",
            "美标 自攻螺钉 连接承载力",
            "自钻螺钉 拔出 拉穿 AISI S100",
            "冷弯型钢 螺钉 倾斜承压 抗剪",
        ),
        inputs=(
            basis_param(),
            Param("diameter", "Nominal screw diameter.", unit="mm", symbol="d", hard_min=2.03, hard_max=6.35),
            Param("head_side_thickness", "Thickness of the sheet under the screw head.", symbol="t_1", **_SHEET),
            Param("far_side_thickness", "Thickness of the other sheet.", symbol="t_2", **_SHEET),
            Param("head_side_strength", "Tensile strength of the sheet under the head.", symbol="F_u1", **_FU),
            Param("far_side_strength", "Tensile strength of the other sheet.", symbol="F_u2", **_FU),
            Param("head_diameter", "Diameter of the head or its integral washer.", unit="mm", symbol="d_h", **_POS),
            Param(
                "washer_diameter",
                "Diameter of a separate steel washer.",
                unit="mm",
                symbol="d_w",
                required=False,
                hard_max=19.1,
                **_POS,
            ),
            Param(
                "washer_thickness",
                "Thickness of that washer.",
                unit="mm",
                symbol="t_w",
                required=False,
                hard_min=0.61,
            ),
            Param(
                "penetration",
                "Depth of the thread in the far sheet, if less than its thickness.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
            Param(
                "screw_shear_strength",
                "Nominal shear strength of the screw, from its maker.",
                unit="N",
                symbol="P_nvs",
                required=False,
                **_POS,
            ),
            Param(
                "screw_tension_strength",
                "Nominal tension strength of the screw, from its maker.",
                unit="N",
                symbol="P_nts",
                required=False,
                **_POS,
            ),
            Param(
                "pull_over_eccentric",
                "Whether the load pulls on one side of the head only, as at the edge of a clip.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The sheet pulls evenly around the head.",
            ),
            Param(
                "shear_force",
                "Required shear per screw.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
            Param(
                "tension_force",
                "Required tension per screw.",
                unit="kN",
                symbol="T",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_shear", "Available shear per screw.", "kN", "V_a"),
            Output("available_tension", "Available tension per screw.", "kN", "T_a"),
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("sheet_shear", "Nominal shear for tilting and bearing.", "kN", "P_nv"),
            Output("pull_out", "Nominal pull-out strength.", "kN", "P_not"),
            Output("pull_over", "Nominal pull-over strength.", "kN", "P_nov"),
            Output("shear_utilisation", "Shear over the available shear.", "1", "U_v"),
            Output("tension_utilisation", "Tension over the available tension.", "1", "U_t"),
            Output("shear_pull_over_utilisation", "Shear with pull-over.", "1", "U_1"),
            Output("shear_pull_out_utilisation", "Shear with pull-out.", "1", "U_2"),
            Output("screw_interaction_utilisation", "Shear with tension in the screw.", "1", "U_3"),
            Output("least_spacing", "Least distance between screws.", "mm", "s_min"),
            Output("least_edge_distance", "Least distance to an edge or end.", "mm", "e_min"),
            Output("pull_over_diameter", "Effective pull-over diameter.", "mm", "d'_w", intermediate=True),
        ),
        formulas=(
            "P_nv = min(4.2·√(t_2³·d)·F_u2, 2.7·t_1·d·F_u1, 2.7·t_2·d·F_u2) for t_2/t_1 ≤ 1",
            "P_nv = min(2.7·t_1·d·F_u1, 2.7·t_2·d·F_u2) for t_2/t_1 ≥ 2.5, linear in between",
            "P_not = 0.85·t_c·d·F_u2, t_c = min(t_p, t_2)",
            "P_nov = 1.5·t_1·d'_w·F_u1, d'_w = d_h + 2·t_w + t_1 ≤ d_w (washer) or d_h ≤ 19.1 mm",
            "V_a, T_a = φ·P_n or P_n/Ω, φ = 0.50 (LRFD), 0.40 (LSD), Ω = 3.00",
            "V/(2.7·t_1·d·F_u1) + 0.71·T/(1.5·t_1·d_w·F_u1) ≤ 1.10·φ, φ = 0.65, 0.55, Ω = 2.35",
            "V/(4.2·√(t_2³·d)·F_u2) + T/P_not ≤ 1.15·φ, φ = 0.60, 0.50, Ω = 2.55",
            "V/P_nvs + T/P_nts ≤ 1.3·φ, φ = 0.50, 0.40, Ω = 3.00",
            "s_min = 3·d, e_min = 1.5·d",
        ),
        assumptions=(
            "Thread-forming or thread-cutting screws, set by the instructions of their maker.",
            "Washers meet the least thickness of J4.4: 1.27 mm for t_1 above 0.686 mm, 1.60 mm above 15.9 mm diameter.",
            "For the interaction, the screws are self-drilling: No. 12 or 14 with pull-over, No. 8 to 14 with pull-out.",
        ),
        limitations=(
            "Rupture and shear-out of the sheets (J6) and diaphragms are separate checks.",
            "The higher factors for screws with strengths from tests (J4.3.2, J4.4.3) are not used.",
            "The code sets no interaction check outside the tested sheet thicknesses. A warning says so.",
        ),
        sources=(s100("J4, J4.1 to J4.5"),),
        related=("mechanical/G-7310", "mechanical/G-7311", "mechanical/G-7117", "mechanical/G-7115"),
        formula=_formula,
    )
)
