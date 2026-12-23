"""mechanical/M-5007 — modulus of a spring material and rate of a spring at another temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import need, optional

CALC_ID = "mechanical/M-5007"
NACA = Source(
    title="W. G. Brombacher and E. R. Melton, Temperature Coefficient of the Modulus of Rigidity of Aircraft Instrument "
    "Diaphragm and Spring Materials, NACA Report 358 (1930)",
    publisher="National Advisory Committee for Aeronautics",
    license_status="public_domain",
    section="Equations 3 and 4, tables I, V, VI, VII and VIII",
    url="https://ntrs.nasa.gov/citations/19930091429",
    note="Read on 2026-12-23. Tested between −25 °C and +50 °C with a torsion pendulum.",
)
PSI = 6.894757293168361e-3  # GPa per 1000 lb/in²
# modulus of rigidity at 0 °C in 10⁶ lb/in² (table VI), temperature coefficient in 10⁻⁵ per °C (table V)
MATERIALS = {
    "music_wire": (11.4, -37.0),
    "oil_tempered_steel": (11.3, -33.0),
    "chrome_vanadium_steel": (12.1, -27.0),
    "chrome_molybdenum_steel": (11.7, -48.0),
    "stainless_steel_13cr": (12.3, -32.0),
    "drill_rod_steel": (11.1, -24.0),
    "phosphor_bronze": (6.42, -48.0),
    "brass": (5.03, -52.0),
    "nickel_silver": (6.25, -44.0),
    "monel_hard": (9.85, -42.0),
    "monel_annealed": (9.68, -38.0),
    "aluminium_half_hard": (3.74, -62.0),
    "duralumin": (3.94, -62.0),
}


def _formula(v, ctx):
    material, own = v["material"], v["temperature_coefficient"]
    if material == "other":
        need(CALC_ID, v, "a material that is not in the list", "reference_modulus", "temperature_coefficient")
        slope = own
    else:
        slope = MATERIALS[material][1] * 1e-5 if own is None else own
    start, end = v["reference_temperature"], v["temperature"]
    low, high = 1.0 + slope * start, 1.0 + slope * end
    if min(low, high) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this coefficient the modulus falls to zero.",
            hint="Give the coefficient per degree, for example −0.0003 1/K for steel.",
        )
    modulus = v["reference_modulus"]
    if modulus is None:
        modulus = MATERIALS[material][0] * 1000.0 * PSI * low
    ratio = high / low
    growth = 1.0 + v["thermal_expansion"] * (end - start)
    rate = ratio * growth
    out = {
        "modulus": modulus * ratio,
        "modulus_change": (ratio - 1.0) * 100.0,
        "rate_change": (rate - 1.0) * 100.0,
        "deflection_change": (1.0 / rate - 1.0) * 100.0,
        "starting_modulus": modulus,
        "coefficient": slope,
    }
    if v["spring_rate"] is not None:
        out["hot_spring_rate"] = v["spring_rate"] * rate
    if min(start, end) < -25.0 or max(start, end) > 50.0:
        ctx.warn(
            "outside_tests",
            "The tests ran between −25 °C and +50 °C. Outside of it the straight line is only an estimate.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of a spring material at temperature",
        version="1.0.0",
        summary="How much the shear modulus of a spring material changes with temperature, and how much softer or stiffer the "
        "spring gets by it. Coefficients of 13 materials from tests; your own coefficient works for shear or Young's modulus.",
        keywords=(
            "modulus temperature",
            "shear modulus temperature",
            "modulus of rigidity temperature coefficient",
            "spring rate temperature",
            "thermoelastic coefficient",
            "Young's modulus temperature coefficient",
            "弹簧材料 温度",
            "切变模量 温度",
            "剪切模量随温度变化",
            "弹性模量温度系数",
            "弹簧刚度 温度",
        ),
        inputs=(
            Param(
                "material",
                "Spring material. Choose other to give your own modulus and coefficient.",
                kind="choice",
                choices=(*MATERIALS, "other"),
            ),
            Param("temperature", "Temperature of the spring.", unit="degC", symbol="T", hard_min=-60.0, hard_max=100.0),
            Param(
                "reference_temperature",
                "Temperature at which the modulus and the spring rate are known.",
                unit="degC",
                symbol="T_0",
                default=20.0,
                default_reason="room temperature",
                hard_min=-60.0,
                hard_max=100.0,
            ),
            optional(
                "reference_modulus",
                "Modulus at the reference temperature from your data sheet. The value of the tests is used if it is missing.",
                "GPa",
                "G_0",
            ),
            Param(
                "temperature_coefficient",
                "Own coefficient: change of the modulus per degree as a share of its value at 0 °C, negative for most metals.",
                unit="1/K",
                symbol="m",
                required=False,
                hard_min=-0.005,
                hard_max=0.005,
            ),
            optional("spring_rate", "Spring rate at the reference temperature.", "N/mm", "R_0"),
            Param(
                "thermal_expansion",
                "Thermal expansion coefficient, to add the growth of the wire and the coil.",
                unit="1/K",
                symbol="α",
                default=0.0,
                default_reason="small beside the change of the modulus",
                hard_min=0.0,
                hard_max=5e-5,
            ),
        ),
        outputs=(
            Output("modulus", "Modulus at the temperature of the spring.", "GPa", "G_T"),
            Output("modulus_change", "Change of the modulus.", "percent", "ΔG"),
            Output("rate_change", "Change of the spring rate, and of the force at the same length.", "percent", "ΔR"),
            Output("deflection_change", "Change of the deflection under the same load.", "percent", "Δs"),
            Output("hot_spring_rate", "Spring rate at the temperature of the spring.", "N/mm", "R_T"),
            Output("starting_modulus", "Modulus at the reference temperature.", "GPa", "G_r", True),
            Output("coefficient", "Coefficient that was used.", "1/K", "m_u", True),
        ),
        formulas=(
            "G_T = G_0·(1 + m·T)/(1 + m·T_0), T and T_0 in °C",
            "R_T = R_0·(G_T/G_0)·(1 + α·(T − T_0))",
            "ΔR = R_T/R_0 − 1, Δs = R_0/R_T − 1",
        ),
        assumptions=(
            "The modulus changes in a straight line with temperature.",
            "The spring works in torsion of the wire (helical spring), or in bending if the coefficient of Young's modulus is given.",
            "The whole spring has one temperature.",
        ),
        limitations=(
            "The tests are from 1930, one sample per material. Other tests on steel differ by about a third in the coefficient. "
            "Use a value of your wire maker if you have it.",
            "The stainless steel of the tests has 13 % chromium and 0.8 % carbon. For the common 18/8 spring wire choose other.",
            "Creep and loss of force after a long time at heat are not included; see M-5008.",
        ),
        sources=(NACA,),
        related=("mechanical/M-5101", "mechanical/M-5008", "mechanical/M-5001"),
        formula=_formula,
    )
)
