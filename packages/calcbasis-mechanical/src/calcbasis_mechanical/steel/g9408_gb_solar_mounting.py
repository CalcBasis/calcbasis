"""mechanical/G-9408 — purlins and cantilever post of a fixed solar mounting table, GB 50797-2012 section 6.8."""

from __future__ import annotations

from math import cos, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9408"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WIND_SHAPE = 1.3  # 6.8.7-1, both directions
G_BAD, G_GOOD, VARIABLE = 1.2, 1.0, 1.4  # 6.8.7
WORKER = 1.0  # kN, 6.8.7-6
PURLIN_LIMIT = {"framed": 200.0, "frameless": 250.0}  # table 6.8.8
POST_DRIFT = 60.0  # 6.8.8-1
POST_SLENDERNESS = 180.0  # table 6.8.9
STEEL_WEIGHT = 78.5  # kN/m³

GB_50797 = Source(
    title="GB 50797-2012, Code for design of photovoltaic power station (光伏发电站设计规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.8.4, 6.8.5, 6.8.7, 6.8.8, 6.8.9",
    note="Importance factor, wind shape factor, load combinations with their factors, 1 kN maintenance load, deflection, "
    "drift and slenderness limits. Method cited; text not reproduced. Read from a public online copy with the "
    "formula images on 2026-12-22. The factor 1.2 for permanent load without earthquake is the one the code states "
    "for the maintenance and earthquake combinations; it gives no separate value.",
)
STATICS = Source(
    title="Simple beam purlins and a cantilever post",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Bending about both purlin axes, base reactions of one post under the resultant loads of its bay, and the "
    "deflection of a cantilever under a force and a moment at the top.",
)


def _formula(v, ctx):
    alpha = v["tilt"] * pi / 180.0
    c, s = cos(alpha), sin(alpha)
    span, width, height, e = v["post_spacing"], v["table_width"], v["post_height"], v["elastic_modulus"]
    if v["wind_eccentricity"] > width / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wind resultant acts outside the table. No result is returned.",
            hint="wind_eccentricity is measured along the slope from the top of the post.",
        )
    strip = width / int(v["purlin_count"])
    wind = WIND_SHAPE * v["wind_pressure"]
    dead, snow = v["module_load"], v["snow_load"]
    gamma_0, f = v["importance_factor"], v["design_strength"]

    # Purlin: (normal line load, in-plane line load, worker load) in kN/m and kN.
    down = (dead * c, dead * s)
    snow_n, snow_t = snow * c * c, snow * c * s
    design = {
        "wind_pressure": (G_BAD * down[0] + VARIABLE * wind, G_BAD * down[1], 0.0),
        "wind_suction": (G_GOOD * down[0] - VARIABLE * wind, G_GOOD * down[1], 0.0),
        "snow": (G_BAD * down[0] + VARIABLE * snow_n, G_BAD * down[1] + VARIABLE * snow_t, 0.0),
        "maintenance": (G_BAD * down[0], G_BAD * down[1], VARIABLE * WORKER),
    }
    side = span / 2.0 if v["sag_rod"] == "midspan" else span
    purlin = {}
    for name, (normal, along, worker) in design.items():
        m_x = abs(normal) * strip * span**2 / 8.0 + worker * c * span / 4.0
        m_y = along * strip * side**2 / 8.0 + worker * s * side / 4.0
        stress = 1.0e6 * (m_x / (v["purlin_stability_factor"] * v["purlin_modulus_x"]) + m_y / v["purlin_modulus_y"])
        purlin[name] = (gamma_0 * stress, m_x, m_y)
    worst = max(purlin, key=lambda k: purlin[k][0])
    stiffness = e * v["purlin_inertia"]
    length = span * 1.0e3
    line = strip * max(down[0] + wind, abs(down[0] - wind), down[0] + snow_n)
    sag = max(
        5.0 * line * length**4 / (384.0 * stiffness),
        5.0 * strip * down[0] * length**4 / (384.0 * stiffness) + WORKER * 1.0e3 * c * length**3 / (48.0 * stiffness),
    )

    # Post: compression, shear and moment at the base.
    area = width * span
    weight = dead * area + STEEL_WEIGHT * v["post_area"] * height / 1.0e6
    push = wind * area
    shear = VARIABLE * push * s
    moment = shear * height + VARIABLE * push * v["wind_eccentricity"]
    base = {
        "wind_pressure": (G_BAD * weight + VARIABLE * push * c, moment),
        "wind_suction": (G_GOOD * weight - VARIABLE * push * c, moment),
        "snow": (G_BAD * weight + VARIABLE * snow * c * area, 0.0),
        "maintenance": (G_BAD * weight + VARIABLE * WORKER, VARIABLE * WORKER * width / 2.0 * c),
    }
    post = {
        k: gamma_0 * (abs(n) * 1.0e3 / v["post_area"] + m * 1.0e6 / v["post_modulus"]) for k, (n, m) in base.items()
    }
    h = height * 1.0e3
    drift = (push * s * 1.0e3 * h**3 / 3.0 + push * v["wind_eccentricity"] * 1.0e6 * h**2 / 2.0) / (
        e * v["post_inertia"]
    )
    slenderness = 2.0 * h / (v["post_inertia"] / v["post_area"]) ** 0.5

    ratios = {
        "purlin_strength_utilization": purlin[worst][0] / f,
        "purlin_deflection_utilization": sag / (length / PURLIN_LIMIT[v["module_type"]]),
        "post_strength_utilization": max(post.values()) / f,
        "post_drift_utilization": drift / (h / POST_DRIFT),
        "post_slenderness_utilization": slenderness / POST_SLENDERNESS,
    }
    out = {
        "utilization": max(ratios.values()),
        **ratios,
        "purlin_deflection": sag,
        "post_drift": drift,
        "base_compression": max(n for n, _ in base.values()),
        "base_uplift": max(0.0, -base["wind_suction"][0]),
        "base_shear": shear,
        "base_moment": max(m for _, m in base.values()),
        "purlin_moment_x": purlin[worst][1],
        "purlin_moment_y": purlin[worst][2],
        "wind_load": wind,
        "post_slenderness": slenderness,
    }
    if out["base_uplift"] > 0.0:
        ctx.warn("uplift", f"Wind suction lifts the post with {out['base_uplift']:.3g} kN; anchor the foundation.")
    if out["utilization"] > 1.0:
        ctx.warn(
            "limit_exceeded",
            f"The table does not pass: {max(ratios, key=ratios.get)} is {out['utilization']:.2f}.",
        )
    return out


def _q(name, description, unit, symbol, **extra):
    return Param(name, description, unit=unit, symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Solar panel mounting purlins and post (GB 50797)",
        version="1.0.0",
        summary=(
            "Check of a fixed-tilt solar table on a single row of cantilever steel posts by the Chinese code GB 50797-2012: "
            "wind, snow and maintenance combinations, biaxial bending and deflection of the purlins, strength, drift and "
            "slenderness of the post, and the reactions on its foundation."
        ),
        keywords=(
            "solar panel mounting structure",
            "photovoltaic support purlin",
            "ground mounted PV table post",
            "GB 50797 photovoltaic support",
            "光伏支架",
            "光伏支架 檩条 立柱",
            "光伏发电站设计规范 GB 50797",
            "太阳能板支架 风荷载",
        ),
        inputs=(
            Param(
                "tilt", "Tilt of the modules from the horizontal.", unit="deg", symbol="α", hard_min=0.0, hard_max=75.0
            ),
            _q("table_width", "Width of the table along the slope.", "m", "B"),
            _q("post_spacing", "Post spacing, the span of the purlins.", "m", "L"),
            _q("post_height", "Height of the post top above the fixed base, at mid-width of the table.", "m", "H"),
            Param(
                "purlin_count",
                "Number of purlins sharing the table equally.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
            ),
            _q("module_load", "Weight of modules, purlins and rafters per area of table.", "kPa", "g"),
            Param("snow_load", "Snow load per horizontal area, 25-year value.", unit="kPa", symbol="s", hard_min=0.0),
            _q(
                "wind_pressure",
                "25-year wind pressure with height and gust factors, without the shape factor.",
                "kPa",
                "w_0",
            ),
            Param(
                "wind_eccentricity",
                "Distance along the slope from the post top to the wind resultant.",
                unit="m",
                symbol="e",
                hard_min=0.0,
            ),
            _q("purlin_modulus_x", "Purlin section modulus for bending normal to the modules.", "mm**3", "W_x"),
            _q("purlin_modulus_y", "Purlin section modulus for bending along the slope.", "mm**3", "W_y"),
            _q("purlin_inertia", "Purlin second moment of area for bending normal to the modules.", "mm**4", "I_x"),
            _q(
                "purlin_stability_factor",
                "Lateral stability factor of the purlin; 1 when the modules hold the compressed flange, also in suction.",
                "1",
                "φ_b",
                hard_max=1.0,
            ),
            _q("post_area", "Post cross-section area.", "mm**2", "A"),
            _q("post_modulus", "Post section modulus in the plane of the tilt.", "mm**3", "W"),
            _q("post_inertia", "Post second moment of area in the plane of the tilt.", "mm**4", "I"),
            _q("design_strength", "Design strength of the steel.", "MPa", "f"),
            Param(
                "module_type",
                "Framed or frameless modules, for the deflection limit.",
                kind="choice",
                choices=tuple(PURLIN_LIMIT),
            ),
            Param(
                "sag_rod",
                "Tie between the purlins along the slope.",
                kind="choice",
                choices=("none", "midspan"),
                default="none",
                default_reason="No tie, on the safe side.",
            ),
            _q(
                "importance_factor",
                "Importance factor.",
                "1",
                "γ_0",
                default=0.95,
                default_reason="GB 50797 clause 6.8.4: 25 years, safety class three.",
            ),
            _q("elastic_modulus", "Elastic modulus.", "MPa", "E", default=206000.0, default_reason="Structural steel."),
        ),
        outputs=(
            Output("utilization", "Largest of the five ratios below.", "1", "U"),
            Output("purlin_strength_utilization", "Purlin stress over design strength.", "1", "U_1"),
            Output("purlin_deflection_utilization", "Purlin deflection over its limit.", "1", "U_2"),
            Output("post_strength_utilization", "Post stress over design strength.", "1", "U_3"),
            Output("post_drift_utilization", "Post top movement over H/60.", "1", "U_4"),
            Output("post_slenderness_utilization", "Post slenderness over 180.", "1", "U_5"),
            Output("purlin_deflection", "Largest purlin deflection normal to the modules.", "mm", "w"),
            Output("post_drift", "Movement of the post top in wind.", "mm", "Δ"),
            Output("base_compression", "Largest design compression at the base.", "kN", "N_max"),
            Output("base_uplift", "Design uplift at the base.", "kN", "N_up"),
            Output("base_shear", "Design shear at the base.", "kN", "V_d"),
            Output("base_moment", "Design moment at the base.", "kN*m", "M_d"),
            Output(
                "purlin_moment_x", "Governing combination, normal to the modules.", "kN*m", "M_x", intermediate=True
            ),
            Output("purlin_moment_y", "Governing combination, along the slope.", "kN*m", "M_y", intermediate=True),
            Output("wind_load", "Wind load normal to the modules.", "kPa", "w_k", intermediate=True),
            Output("post_slenderness", "Slenderness of the cantilever post.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "w_k = ±1.3·w_0",
            "S = 1.2·G + 1.4·W, 1.0·G − 1.4·W, 1.2·G + 1.4·S_k",
            "γ_0·(M_x/(φ_b·W_x) + M_y/W_y) ≤ f",
            "M_d = 1.4·w_k·B·L·(H·sin α + e)",
            "γ_0·(N/A + M_d/W) ≤ f",
            "Δ = w_k·B·L·(H³·sin α/3 + e·H²/2)/(E·I) ≤ H/60",
            "λ = 2·H/i ≤ 180",
        ),
        assumptions=(
            "Purlins are single spans that share the load equally; the post is fixed at its base and free at its top.",
            "Wind and snow are not combined, as in the code. The wind resultant is eccentric in the worse sense.",
            "The 1 kN maintenance load acts at mid-span of a purlin and at the edge of the table for the post.",
        ),
        limitations=(
            "Temperature and earthquake combinations are not included.",
            "Column stability of the post is not checked; use the base forces in a beam-column calculation. Local "
            "buckling, connections, rafters and foundations are separate checks.",
            "The load factors are those printed in GB 50797-2012; check whether a later mandatory code sets higher ones.",
            "Tracking systems, tables on two rows of posts and roof or facade mounting are not covered.",
        ),
        sources=(GB_50797, STATICS),
        related=("mechanical/G-7201", "mechanical/G-7203", "mechanical/G-4209"),
        formula=_formula,
    )
)
