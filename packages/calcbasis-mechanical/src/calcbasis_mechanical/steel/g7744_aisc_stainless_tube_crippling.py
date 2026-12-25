"""mechanical/G-7744 — concentrated force on a stainless steel tube, AISC 370-25 section J12."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7744"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    wall = v["wall_thickness"]
    radius = 2.0 * wall if v["inside_radius"] is None else v["inside_radius"]
    flat = v["height"] - 2.0 * (wall + radius)
    if flat <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no flat web is left between the corners. No result is returned.",
            hint="Check the height, the wall thickness and the corner radius.",
        )
    limits = {
        "h/t": (flat / wall, 60.0),
        "l_b/t": (v["bearing_length"] / wall, 55.0),
        "l_b/h": (v["bearing_length"] / flat, 3.0),
        "r/t": (radius / wall, 2.0),
    }
    for name, (value, most) in limits.items():
        if value > most + 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {name} = {value:.1f} is above {most:.0f}, the limit of the tests. No result is returned.",
                hint="Use a thicker wall or another bearing length, or test the detail.",
            )
    nominal = v["coefficient"] * wall**2 * v["yield_strength"] / 1e3
    nominal *= 1.0 - v["radius_coefficient"] * sqrt(radius / wall)
    nominal *= 1.0 + v["bearing_coefficient"] * sqrt(v["bearing_length"] / wall)
    nominal *= 1.0 - v["slenderness_coefficient"] * sqrt(flat / wall)
    if nominal <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the coefficients leave no strength. No result is returned.",
            hint="Take all four coefficients from the same row of Table J12.1.",
        )
    out = {
        "design_strength": 0.90 * nominal,
        "allowable_strength": nominal / 1.67,
        "nominal_strength": nominal,
        "web_slenderness": flat / wall,
        "flat_height": flat,
        "near_distance": 1.5 * flat,
    }
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Concentrated force on a stainless steel square or rectangular tube (AISC 370-25)",
        version="1.0.0",
        summary="Strength of the two webs of a square or rectangular stainless steel tube under a concentrated compressive force or a support reaction, ANSI/AISC 370-25 section J12.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless HSS web crippling",
            "stainless tube concentrated load",
            "stainless box beam support reaction",
            "AISC 370 J12",
            "stainless RHS bearing",
            "web crippling EOF IOF ETF ITF",
            "不锈钢方管 集中力",
            "不锈钢矩形管 腹板压皱",
            "不锈钢管 支座反力",
        ),
        inputs=(
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "height", "Outside height of the tube, in the direction of the force.", unit="mm", symbol="H", **_POS
            ),
            Param(
                "wall_thickness",
                "Design wall thickness. Use the design thickness: 0.95 times the nominal one for hollow sections and for parts up to 5 mm, unless the product standard keeps the tolerance within 5 %.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "inside_radius",
                "Inside corner radius. Leave out if it is not known: 2 t.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
            ),
            Param("bearing_length", "Length of the bearing along the tube.", unit="mm", symbol="l_b", **_POS),
            Param(
                "coefficient",
                "Coefficient C from Table J12.1 of AISC 370 for the load case: near an end or not, and one flange loaded or two.",
                unit="1",
                symbol="C",
                hard_max=20.0,
                **_POS,
            ),
            Param(
                "radius_coefficient",
                "Coefficient C_r for the corner radius from the same row.",
                unit="1",
                symbol="C_r",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "bearing_coefficient",
                "Coefficient C_l for the bearing length from the same row.",
                unit="1",
                symbol="C_l",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "slenderness_coefficient",
                "Coefficient C_h for the slenderness of the web from the same row.",
                unit="1",
                symbol="C_h",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param("force", "Factored force (LRFD).", unit="kN", symbol="R_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design strength, LRFD.", "kN", "φ·R_n"),
            Output("allowable_strength", "Allowable strength, ASD.", "kN", "R_n/Ω"),
            Output("use", "Force over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength of the whole tube, both webs.", "kN", "R_n"),
            Output("web_slenderness", "Flat height over thickness.", "1", "h/t"),
            Output(
                "near_distance",
                "Distance that decides the load case: up to it a force is near the end, or near the opposite force.",
                "mm",
                "l_n",
            ),
            Output("flat_height", "Flat height of the web.", "mm", "h", intermediate=True),
        ),
        formulas=(
            "h = H − 2·(t + r), r = 2·t if not known",
            "R_n = C·t²·F_y·(1 − C_r·√(r/t))·(1 + C_l·√(l_b/t))·(1 − C_h·√(h/t))",
            "limits: h/t ≤ 60, l_b/t ≤ 55, l_b/h ≤ 3, r/t ≤ 2",
            "l_n = 1.5·h",
            "φ = 0.90, Ω = 1.67",
        ),
        assumptions=("The force is compressive and acts at right angles to the loaded wall.",),
        limitations=(
            "The load case follows from two distances: the edge of the bearing to the end of the tube, and to the next force on the opposite side. Compare both with l_n.",
            "The equation comes from tests. It is not used outside the limits.",
            "Tensile forces are not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section J12, equation J12-1 and the limits of Table J12.1",
                note="Concentrated forces on tubes. The coefficients of the table are inputs. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7743",
            "mechanical/G-7733",
            "mechanical/G-7738",
        ),
        formula=_formula,
    )
)
