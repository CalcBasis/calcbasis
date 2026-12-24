"""mechanical/C-2505 — Liquefaction safety factor by the NCEER 1997 method (SPT, CPT, Vs)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import nceer1997, positive

CALC_ID = "mechanical/C-2505"
SCOPE = "Simplified methods for level ground, based on what was seen after past earthquakes. They do not replace a study of the site."

PRESSURE = 100.0  # kPa


def stress_reduction(depth):
    if depth <= 9.15:
        return 1.0 - 0.00765 * depth
    return 1.174 - 0.0267 * depth


def _spt(v, stress):
    count, fines = v["blow_count"], v["fines_content"]
    if count is None or fines is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the SPT method needs blow_count and fines_content.",
            hint="blow_count is the count N60 for an energy ratio of 60 %, corrected for rod, borehole and sampler, not for the depth.",
        )
    normal = count * min(math.sqrt(PRESSURE / stress), 2.0)
    if fines <= 5.0:
        alpha, beta = 0.0, 1.0
    elif fines < 35.0:
        alpha, beta = math.exp(1.76 - 190.0 / fines**2), 0.99 + fines**1.5 / 1000.0
    else:
        alpha, beta = 5.0, 1.2
    x = alpha + beta * normal
    if x >= 30.0:
        return x, None
    top = 0.048 - 0.004721 * x + 0.0006136 * x**2 - 1.673e-5 * x**3
    return x, top / (1.0 - 0.1248 * x + 0.009578 * x**2 - 0.0003285 * x**3 + 3.714e-6 * x**4)


def _index(q, friction, total, stress, power):
    tip = (q - total) / PRESSURE * (PRESSURE / stress) ** power
    return math.hypot(3.47 - math.log10(tip), 1.22 + math.log10(friction))


def _cpt(v, total, stress, ctx):
    q, sleeve = v["cone_resistance"], v["sleeve_friction"]
    if q is None or sleeve is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the cone method needs cone_resistance and sleeve_friction.",
            hint="Both come from the same depth of the sounding.",
        )
    if q <= total or sleeve <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the cone resistance must be above the soil pressure and the friction above zero.",
            hint="All values are in kPa.",
        )
    ratio = 100.0 * sleeve / (q - total)
    power, index = 1.0, _index(q, ratio, total, stress, 1.0)
    if index > 2.6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the soil behaviour index is {index:.4g}, above 2.6. This is a clayey soil.",
            hint="Take a sample and use rules for clay, such as C-2508.",
        )
    power, index = 0.5, _index(q, ratio, total, stress, 0.5)
    if index > 2.6:
        power, index = 0.7, _index(q, ratio, total, stress, 0.7)
    grain = 1.0
    if index > 1.64 and not (index < 2.36 and ratio < 0.5):
        grain = -0.403 * index**4 + 5.581 * index**3 - 21.63 * index**2 + 33.75 * index - 17.88
    x = grain * q / PRESSURE * min((PRESSURE / stress) ** power, 2.0)
    ctx.warn("soil_index", f"Soil behaviour index {index:.4g}, factor for fines {grain:.4g}.")
    if x >= 160.0:
        return x, None
    return x, 0.833 * x / 1000.0 + 0.05 if x < 50.0 else 93.0 * (x / 1000.0) ** 3 + 0.08


def _velocity(v, stress):
    speed, fines = v["shear_wave_velocity"], v["fines_content"]
    if speed is None or fines is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the wave method needs shear_wave_velocity and fines_content.",
            hint="The velocity is the one measured at this depth.",
        )
    x = speed * (PRESSURE / stress) ** 0.25
    limit = (
        220.0
        if fines <= 5.0
        else 200.0
        if fines >= 35.0
        else 210.0
        if fines <= 20.0
        else 210.0 - 10.0 * (fines - 20.0) / 15.0
    )
    if x >= limit:
        return x, None
    return x, 0.03 * (x / 100.0) ** 2 + 0.9 / (limit - x) - 0.9 / limit


def _formula(v, ctx):
    depth, total, stress, size = v["depth"], v["total_stress"], v["effective_stress"], v["magnitude"]
    if stress > total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective stress is above the total stress.",
            hint="Subtract the water pressure from the total stress.",
        )
    if depth > 23.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the simplified method is not proven below 23 m.",
            hint="Use a site response analysis.",
        )
    load = 0.65 * v["surface_acceleration"] * total / stress * stress_reduction(depth)
    method = v["method"]
    if method == "spt":
        x, base = _spt(v, stress)
    elif method == "cpt":
        x, base = _cpt(v, total, stress, ctx)
    else:
        x, base = _velocity(v, stress)
    scale = 10.0**2.24 / size**2.56
    if stress > PRESSURE * (1.0 + 1e-9) and v["overburden_factor"] == 1.0:
        ctx.warn("overburden_factor", "Above 100 kPa the strength ratio falls. Read K_σ from Figure 14 of the report.")
    result = {"cyclic_stress_ratio": load, "normalized_resistance": x, "magnitude_factor": scale}
    if base is None:
        ctx.warn("too_dense", "The soil is too dense to liquefy by this method. No safety factor is given.")
        return {**result, "liquefies": 0.0}
    strength = base * scale * v["overburden_factor"]
    safety = strength / load
    if safety <= 1.0:
        ctx.warn("liquefies", f"The soil liquefies in this earthquake: safety factor {safety:.4g}.")
    return {
        **result,
        "liquefies": 1.0 if safety <= 1.0 else 0.0,
        "resistance_ratio_7_5": base,
        "cyclic_resistance_ratio": strength,
        "safety_factor": safety,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquefaction safety factor by the NCEER 1997 method (SPT, CPT, Vs)",
        version="1.0.0",
        summary="Safety factor of sand and silty sand against liquefaction from blow counts, cone resistance or shear wave velocity, with the simplified method of Seed and Idriss as updated by the NCEER workshop.",
        keywords=(
            "liquefaction triggering",
            "simplified procedure",
            "Seed and Idriss",
            "cyclic stress ratio",
            "cyclic resistance ratio",
            "CSR",
            "CRR",
            "magnitude scaling factor",
            "N160",
            "soil behaviour type index",
            "Robertson and Wride",
            "Andrus and Stokoe",
            "液化安全系数",
            "循环应力比",
            "循环阻力比",
            "震级修正系数",
            "静力触探液化判别",
            "剪切波速液化判别",
            "NCEER",
        ),
        inputs=(
            Param("method", "Field test: spt, cpt or shear_wave.", kind="choice", choices=("spt", "cpt", "shear_wave")),
            positive("depth", "Depth of the point.", "m", "z"),
            positive(
                "surface_acceleration",
                "Peak acceleration at the ground surface as a share of gravity.",
                "1",
                "a_g",
                hard_max=2.0,
            ),
            Param("magnitude", "Moment magnitude of the earthquake.", symbol="M_w", hard_min=5.5, hard_max=8.5),
            positive("total_stress", "Total vertical stress at this depth.", "kPa", "σ_v"),
            positive("effective_stress", "Effective vertical stress at this depth.", "kPa", "σ_e"),
            positive(
                "blow_count", "SPT: blow count N60 for 60 % energy, not corrected for the depth.", "1", "N_60", False
            ),
            Param(
                "fines_content",
                "SPT and wave velocity: fines content.",
                unit="percent",
                symbol="FC",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("cone_resistance", "CPT: cone resistance.", "kPa", "q_c", False),
            positive("sleeve_friction", "CPT: sleeve friction.", "kPa", "f_s", False),
            positive("shear_wave_velocity", "Shear wave velocity at this depth.", "m/s", "V_s", False),
            Param(
                "overburden_factor",
                "Factor for stresses above 100 kPa, Figure 14 of the report.",
                unit="1",
                symbol="K_σ",
                default=1.0,
                default_reason="right up to 100 kPa",
                hard_min=0.3,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("cyclic_stress_ratio", "Cyclic stress ratio of the earthquake.", "1", "CSR"),
            Output(
                "normalized_resistance",
                "Test value for 100 kPa and clean sand; the velocity only for 100 kPa.",
                "1",
                "x_1",
            ),
            Output("magnitude_factor", "Magnitude scaling factor.", "1", "MSF"),
            Output("liquefies", "1 when the soil liquefies, else 0.", "1", "L_i"),
            Output("resistance_ratio_7_5", "Cyclic resistance ratio for magnitude 7.5.", "1", "CRR_0"),
            Output("cyclic_resistance_ratio", "Cyclic resistance ratio for this earthquake.", "1", "CRR"),
            Output("safety_factor", "Safety factor against liquefaction.", "1", "F_L"),
        ),
        formulas=(
            "CSR = 0.65·a_g·σ_v/σ_e·r_d",
            "r_d = 1 − 0.00765·z to 9.15 m, then 1.174 − 0.0267·z",
            "SPT: x_1 = α + β·N_60·√(100/σ_e), CRR_0 below x_1 = 30 from equation 4",
            "CPT: x_1 = K_c·q_c/100·(100/σ_e)^n",
            "CRR_0 = 93·(x_1/1000)³ + 0.08, for x_1 < 50: 0.833·x_1/1000 + 0.05",
            "velocity: CRR_0 = 0.03·(x_1/100)² + 0.9/(V_c − x_1) − 0.9/V_c",
            "MSF = 10^2.24/M_w^2.56, F_L = CRR_0·MSF·K_σ/CSR",
        ),
        assumptions=(
            "The ground is level and no static shear stress acts.",
            "The reference pressure is 100 kPa.",
            "MSF is the curve of Idriss, the lower end of the range that the workshop recommends.",
        ),
        limitations=(
            SCOPE,
            "The method was drawn from sites of the Holocene and depths of less than 15 m.",
            "Gravel, clay and cemented or old soil need other methods. Thin layers need a correction of the cone resistance.",
            "Newer versions of the method exist since 2001 and give other values.",
        ),
        sources=(
            nceer1997(
                "Chapter 1, equations 1 to 26, Figure 14",
                "Stress ratio, resistance curves, fines corrections and magnitude factors.",
            ),
        ),
        related=(
            "mechanical/L-8008",
            "mechanical/C-2506",
            "mechanical/C-2502",
            "mechanical/C-1107",
        ),
        formula=_formula,
    )
)
