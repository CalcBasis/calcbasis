"""mechanical/L-6308 — anchor reactions of equipment under seismic force, statics."""

from __future__ import annotations

from math import hypot, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6308"


def group(rows):
    """Centroid and second moments of the anchor group, m and m²."""
    n = len(rows)
    xc, yc = sum(r["x"] for r in rows) / n, sum(r["y"] for r in rows) / n
    points = [(r["x"] - xc, r["y"] - yc) for r in rows]
    return xc, yc, points, sum(x * x for x, _ in points), sum(y * y for _, y in points), sum(x * y for x, y in points)


def norm2(a, b, c, d):
    """Largest singular value of [[a, b], [c, d]]."""
    s = a * a + b * b + c * c + d * d
    det = a * d - b * c
    return sqrt((s + sqrt(max(s * s - 4.0 * det * det, 0.0))) / 2.0)


def _formula(v, ctx):
    warn_edition(ctx)
    rows, n = v["anchors"], len(v["anchors"])
    xc, yc, points, sxx, syy, sxy = group(rows)
    det = sxx * syy - sxy * sxy
    if det <= 1e-9 * (sxx + syy) ** 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the anchors lie on one line.",
            hint="Give at least three anchors that do not lie on one line.",
        )
    ex, ey = v["centre_x"] - xc, v["centre_y"] - yc
    force, moment = v["horizontal_force"], v["horizontal_force"] * v["centre_height"]
    down = v["dead_factor_max"] * v["weight"] + v["vertical_force"]
    up = v["dead_factor_min"] * v["weight"] - v["vertical_force"]
    tension, compression, shear = [], [], []
    for x, y in points:
        gx, gy = (syy * x - sxy * y) / det, (sxx * y - sxy * x) / det
        share = 1.0 / n + gx * ex + gy * ey
        swing = moment * hypot(gx, gy)
        tension.append(swing - up * share)
        compression.append(swing + down * share)
        j = sxx + syy
        shear.append(force * norm2(1.0 / n + y * ey / j, -y * ex / j, -x * ey / j, 1.0 / n + x * ex / j))
    worst = max(range(n), key=lambda i: round(tension[i], 9))
    if tension[worst] <= 0.0:
        ctx.warn("no_uplift", "No anchor is in tension.")
    return {
        "anchor_tension": max(tension[worst], 0.0),
        "anchor_shear": max(shear),
        "anchor_compression": max(compression),
        "critical_anchor": float(worst + 1),
        "overturning_moment": moment,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchor tension and shear of equipment under seismic force",
        version="1.0.0",
        summary="Largest tension, shear and compression in the anchors of a rigid piece of equipment under a horizontal seismic force from any direction, for any anchor layout and an eccentric centre of gravity.",
        keywords=(
            "equipment anchorage",
            "anchor bolt tension seismic",
            "anchor reactions",
            "overturning of equipment",
            "anchor layout",
            "eccentric centre of gravity",
            "four anchor bolts",
            "设备锚固",
            "锚栓拉力",
            "设备抗震锚栓反力",
            "倾覆",
        ),
        inputs=(
            Param(
                "anchors",
                "Position of each anchor.",
                kind="table",
                min_rows=3,
                max_rows=60,
                fields=(
                    Param("x", "Coordinate x.", unit="m", symbol="x_i", hard_min=-100.0, hard_max=100.0),
                    Param("y", "Coordinate y.", unit="m", symbol="y_i", hard_min=-100.0, hard_max=100.0),
                ),
            ),
            Param(
                "horizontal_force",
                "Horizontal seismic force at the centre of gravity (mechanical/L-6301).",
                unit="kN",
                symbol="F_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("weight", "Operating weight.", unit="kN", symbol="W_p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "vertical_force",
                "Vertical seismic force, up or down (mechanical/L-6301).",
                unit="kN",
                symbol="F_pv",
                hard_min=0.0,
            ),
            Param(
                "centre_height",
                "Height of the centre of gravity above the anchor plane.",
                unit="m",
                symbol="h_g",
                hard_min=0.0,
            ),
            Param(
                "centre_x",
                "Coordinate x of the centre of gravity.",
                unit="m",
                symbol="x_g",
                default=0.0,
                default_reason="Origin at the centre of gravity.",
                hard_min=-100.0,
                hard_max=100.0,
            ),
            Param(
                "centre_y",
                "Coordinate y of the centre of gravity.",
                unit="m",
                symbol="y_g",
                default=0.0,
                default_reason="Origin at the centre of gravity.",
                hard_min=-100.0,
                hard_max=100.0,
            ),
            Param(
                "dead_factor_min",
                "Factor on dead load where it resists.",
                symbol="γ_min",
                default=0.9,
                default_reason="Combination 7 of ASCE 7-02 2.3.2.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "dead_factor_max",
                "Factor on dead load where it adds.",
                symbol="γ_max",
                default=1.2,
                default_reason="Combination 5 of ASCE 7-02 2.3.2.",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("anchor_tension", "Largest anchor tension.", "kN", "N_t"),
            Output("anchor_shear", "Largest anchor shear.", "kN", "V_a"),
            Output("anchor_compression", "Largest compression at an anchor.", "kN", "N_c"),
            Output("critical_anchor", "Row number of the anchor with the largest tension.", "1", "i"),
            Output("overturning_moment", "Overturning moment in the anchor plane.", "kN*m", "M_o"),
        ),
        formulas=(
            "M_o = F_p h_g",
            "N_t = M_o |S⁻¹ r_i| − (γ_min W_p − F_pv)(1/n + r_iᵀ S⁻¹ e), S = Σ r_i r_iᵀ",
            "N_c = M_o |S⁻¹ r_i| + (γ_max W_p + F_pv)(1/n + r_iᵀ S⁻¹ e)",
            "V_a = largest value over all directions u of |F_p u/n + F_p (e × u) k × r_i/Σ r²|",
        ),
        assumptions=(
            "The base is rigid, all anchors are alike, and the equipment stands on the anchor points alone, so the forces vary linearly over the group.",
            "The horizontal force can come from any direction; r_i is the position of anchor i and e that of the centre of gravity, both from the centroid of the group.",
        ),
        limitations=(
            "The formulas are own derivations from statics. A base plate in contact with the floor can move the compression to its edge and change the tension; prying is not included.",
            "For vibration isolators and flexible bases use the stiffness of each support instead.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            Source(
                title="Rigid anchor group, linear distribution of forces",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="",
                note="Equilibrium of a rigid body on n equal elastic supports, maximised over the direction of the horizontal force; derived here.",
            ),
            asce7_02(
                "2.3.2, 9.6.1.3, 9.6.1.6.3",
                "Load factors of combinations 5 and 7, and the call to consider eccentricity and prying.",
            ),
        ),
        related=(
            "mechanical/L-6301",
            "mechanical/L-6309",
        ),
        formula=_formula,
    )
)
