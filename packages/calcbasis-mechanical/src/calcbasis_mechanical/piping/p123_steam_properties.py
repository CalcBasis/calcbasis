"""mechanical/P-123 — properties of water and steam by IAPWS-IF97, regions 1, 2 and 4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p122_water_properties import IF97_N, vapour_pressure

CALC_ID = "mechanical/P-123"

IF97 = Source(
    title="IAPWS, Revised Release on the IAPWS Industrial Formulation 1997 for the Thermodynamic Properties of "
    "Water and Steam (IAPWS-IF97), 2007",
    license_status="method_cited",
    note="Region 1 (liquid) and region 2 (vapour) Gibbs energy equations, the region 4 saturation equations "
    "and the boundary between regions 2 and 3. The coefficient tables were taken from the open source "
    "'iapws' Python package, which transcribes the release, and this implementation reproduces the "
    "verification values of the release (for example v = 0.00100215168 m³/kg and h = 115.331273 kJ/kg at "
    "300 K and 3 MPa; v = 39.4913866 m³/kg and h = 2549.91145 kJ/kg at 300 K and 0.0035 MPa) as quoted in "
    "that package. The release itself was not read here.",
    url="http://www.iapws.org/relguide/IF97-Rev.html",
)

R_WATER = 0.461526  # kJ/(kg·K), specific gas constant used by IF97
T0 = 273.15
T_TRIPLE = 273.16  # K
T_23 = 623.15  # K, upper temperature of region 1 and of the saturation range handled here
T_MAX = 1073.15  # K, upper temperature of region 2
P_MAX = 100.0  # MPa
B23 = (0.34805185628969e3, -0.11671859879975e1, 0.10192970039326e-2)

# IAPWS-IF97 region 1: exponents I, J and coefficients n of the Gibbs energy (Table 2 of the release)
REGION1 = (
    (0, -2, 0.14632971213167),
    (0, -1, -0.84548187169114),
    (0, 0, -3.756360367204),
    (0, 1, 3.3855169168385),
    (0, 2, -0.95791963387872),
    (0, 3, 0.15772038513228),
    (0, 4, -0.016616417199501),
    (0, 5, 0.00081214629983568),
    (1, -9, 0.00028319080123804),
    (1, -7, -0.00060706301565874),
    (1, -1, -0.018990068218419),
    (1, 0, -0.032529748770505),
    (1, 1, -0.021841717175414),
    (1, 3, -5.283835796993e-05),
    (2, -3, -0.00047184321073267),
    (2, 0, -0.00030001780793026),
    (2, 1, 4.7661393906987e-05),
    (2, 3, -4.4141845330846e-06),
    (2, 17, -7.2694996297594e-16),
    (3, -4, -3.1679644845054e-05),
    (3, 0, -2.8270797985312e-06),
    (3, 6, -8.5205128120103e-10),
    (4, -5, -2.2425281908e-06),
    (4, -2, -6.5171222895601e-07),
    (4, 10, -1.4341729937924e-13),
    (5, -8, -4.0516996860117e-07),
    (8, -11, -1.2734301741641e-09),
    (8, -6, -1.7424871230634e-10),
    (21, -29, -6.8762131295531e-19),
    (23, -31, 1.4478307828521e-20),
    (29, -38, 2.6335781662795e-23),
    (30, -39, -1.1947622640071e-23),
    (31, -40, 1.8228094581404e-24),
    (32, -41, -9.3537087292458e-26),
)
# IAPWS-IF97 region 2, ideal-gas part: exponents J and coefficients n (Table 10)
REGION2_IDEAL = (
    (0, -9.6927686500217),
    (1, 10.086655968018),
    (-5, -0.005608791128302),
    (-4, 0.071452738081455),
    (-3, -0.40710498223928),
    (-2, 1.4240819171444),
    (-1, -4.383951131945),
    (2, -0.28408632460772),
    (3, 0.021268463753307),
)
# IAPWS-IF97 region 2, residual part: exponents I, J and coefficients n (Table 11)
REGION2_RESIDUAL = (
    (1, 0, -0.0017731742473213),
    (1, 1, -0.017834862292358),
    (1, 2, -0.045996013696365),
    (1, 3, -0.057581259083432),
    (1, 6, -0.05032527872793),
    (2, 1, -3.3032641670203e-05),
    (2, 2, -0.00018948987516315),
    (2, 4, -0.0039392777243355),
    (2, 7, -0.043797295650573),
    (2, 36, -2.6674547914087e-05),
    (3, 0, 2.0481737692309e-08),
    (3, 1, 4.3870667284435e-07),
    (3, 3, -3.227767723857e-05),
    (3, 6, -0.0015033924542148),
    (3, 35, -0.040668253562649),
    (4, 1, -7.8847309559367e-10),
    (4, 2, 1.2790717852285e-08),
    (4, 3, 4.8225372718507e-07),
    (5, 7, 2.2922076337661e-06),
    (6, 3, -1.6714766451061e-11),
    (6, 16, -0.0021171472321355),
    (6, 35, -23.895741934104),
    (7, 0, -5.905956432427e-18),
    (7, 11, -1.2621808899101e-06),
    (7, 25, -0.038946842435739),
    (8, 8, 1.1256211360459e-11),
    (8, 36, -8.2311340897998),
    (9, 13, 1.9809712802088e-08),
    (10, 4, 1.0406965210174e-19),
    (10, 10, -1.0234747095929e-13),
    (10, 14, -1.0018179379511e-09),
    (16, 29, -8.0882908646985e-11),
    (16, 50, 0.10693031879409),
    (18, 57, -0.33662250574171),
    (20, 20, 8.9185845355421e-25),
    (20, 35, 3.0629316876232e-13),
    (20, 48, -4.2002467698208e-06),
    (21, 21, -5.9056029685639e-26),
    (22, 53, 3.7826947613457e-06),
    (23, 39, -1.2768608934681e-15),
    (24, 26, 7.3087610595061e-29),
    (24, 40, 5.5414715350778e-17),
    (24, 58, -9.436970724121e-07),
)


def region1(temp: float, pressure: float) -> dict:
    """Liquid water: v (m³/kg), h (kJ/kg), s and cp (kJ/(kg·K)); temp in K, pressure in MPa."""
    pi, tau = pressure / 16.53, 1386.0 / temp
    a, b = 7.1 - pi, tau - 1.222
    g = gp = gt = gtt = 0.0
    for i, j, n in REGION1:
        g += n * a**i * b**j
        gp -= n * i * a ** (i - 1) * b**j
        gt += n * a**i * j * b ** (j - 1)
        gtt += n * a**i * j * (j - 1) * b ** (j - 2)
    return {
        "v": pi * gp * R_WATER * temp / pressure / 1000.0,
        "h": tau * gt * R_WATER * temp,
        "s": R_WATER * (tau * gt - g),
        "cp": -R_WATER * tau**2 * gtt,
    }


def region2(temp: float, pressure: float) -> dict:
    """Steam: v (m³/kg), h (kJ/kg), s and cp (kJ/(kg·K)); temp in K, pressure in MPa."""
    pi, tau = pressure, 540.0 / temp
    g, gp = math.log(pi), 1.0 / pi
    gt = gtt = 0.0
    for j, n in REGION2_IDEAL:
        g += n * tau**j
        gt += n * j * tau ** (j - 1)
        gtt += n * j * (j - 1) * tau ** (j - 2)
    b = tau - 0.5
    for i, j, n in REGION2_RESIDUAL:
        g += n * pi**i * b**j
        gp += n * i * pi ** (i - 1) * b**j
        gt += n * pi**i * j * b ** (j - 1)
        gtt += n * pi**i * j * (j - 1) * b ** (j - 2)
    return {
        "v": pi * gp * R_WATER * temp / pressure / 1000.0,
        "h": tau * gt * R_WATER * temp,
        "s": R_WATER * (tau * gt - g),
        "cp": -R_WATER * tau**2 * gtt,
    }


def saturation_temperature(pressure: float) -> float:
    """Saturation temperature in K from pressure in MPa (IF97 region 4 backward equation)."""
    n = IF97_N
    beta = pressure**0.25
    e = beta**2 + n[2] * beta + n[5]
    f = n[0] * beta**2 + n[3] * beta + n[6]
    g = n[1] * beta**2 + n[4] * beta + n[7]
    d = 2.0 * g / (-f - math.sqrt(f**2 - 4.0 * e * g))
    return (n[9] + d - math.sqrt((n[9] + d) ** 2 - 4.0 * (n[8] + n[9] * d))) / 2.0


def saturation_pressure(temp: float) -> float:
    """Saturation pressure in MPa from temperature in K."""
    return vapour_pressure(temp - T0) / 1000.0


P_SAT_MIN = saturation_pressure(T_TRIPLE)
P_SAT_MAX = saturation_pressure(T_23)


def saturation_state(temp: float, pressure: float) -> dict:
    """Saturated liquid and vapour properties at a consistent (temp K, pressure MPa) pair."""
    liquid, vapour = region1(temp, pressure), region2(temp, pressure)
    return {"liquid": liquid, "vapour": vapour, "h_fg": vapour["h"] - liquid["h"]}


def _range_error(text: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        text,
        hint="This calculation covers liquid water up to 350 °C and 100 MPa, steam up to 800 °C, and "
        "saturation from 0.01 °C to 350 °C (0.6117 kPa to 16.53 MPa). The near-critical region is not included.",
    )


def _formula(v, ctx):
    p_kpa, t_c, x = v["pressure"], v["temperature"], v["quality"]
    if p_kpa is None and t_c is None:
        raise CalcError(
            "missing_input",
            "Give pressure, temperature, or both.",
            hint="Give both for compressed water or superheated steam; give one for saturation properties.",
        )
    if p_kpa is not None and t_c is not None:
        if x is not None:
            raise CalcError(
                "invalid_value",
                "quality applies to saturation only: give pressure or temperature, not both, with it.",
                hint="For wet steam give the pressure and the quality.",
            )
        temp, p = t_c + T0, p_kpa / 1000.0
        if temp < T_TRIPLE - 1e-6 or temp > T_MAX or p > P_MAX:
            raise _range_error("The state is outside the range of IAPWS-IF97 regions 1 and 2.")
        out = {}
        if temp <= T_23:
            p_sat = saturation_pressure(temp)
            if abs(p - p_sat) <= 1e-9 * p_sat:
                raise CalcError(
                    "invalid_value",
                    "The pressure and temperature given lie on the saturation line, where the state is not "
                    "defined by them alone.",
                    hint="Give only the pressure (or only the temperature) and, for wet steam, the quality.",
                )
            state = region1(temp, p) if p > p_sat else region2(temp, p)
            out["phase_is_vapour"] = 0.0 if p > p_sat else 1.0
        else:
            if p > B23[0] + B23[1] * temp + B23[2] * temp**2:
                raise _range_error("The state is in the near-critical region 3 of IAPWS-IF97.")
            state = region2(temp, p)
            out["phase_is_vapour"] = 1.0
        if P_SAT_MIN <= p <= P_SAT_MAX:
            t_sat = saturation_temperature(p)
            out["saturation_temperature"] = t_sat - T0
            out["superheat"] = temp - t_sat
        out.update(
            specific_volume=state["v"],
            density=1.0 / state["v"],
            enthalpy=state["h"],
            entropy=state["s"],
            isobaric_heat_capacity=state["cp"],
        )
        return out
    if p_kpa is not None:
        p = p_kpa / 1000.0
        if p < P_SAT_MIN or p > P_SAT_MAX:
            raise _range_error("The pressure is outside the saturation range covered.")
        temp = saturation_temperature(p)
    else:
        temp = t_c + T0
        if temp < T_TRIPLE - 1e-6 or temp > T_23:
            raise _range_error("The temperature is outside the saturation range covered.")
        p = saturation_pressure(temp)
    sat = saturation_state(temp, p)
    liquid, vapour = sat["liquid"], sat["vapour"]
    out = {
        "saturation_temperature": temp - T0,
        "saturation_pressure": p * 1000.0,
        "liquid_enthalpy": liquid["h"],
        "vapour_enthalpy": vapour["h"],
        "evaporation_enthalpy": sat["h_fg"],
        "liquid_specific_volume": liquid["v"],
        "vapour_specific_volume": vapour["v"],
        "liquid_entropy": liquid["s"],
        "vapour_entropy": vapour["s"],
    }
    if x is not None:
        vol = liquid["v"] + x * (vapour["v"] - liquid["v"])
        out.update(
            specific_volume=vol,
            density=1.0 / vol,
            enthalpy=liquid["h"] + x * sat["h_fg"],
            entropy=liquid["s"] + x * (vapour["s"] - liquid["s"]),
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water and steam properties (IAPWS-IF97)",
        version="1.1.0",
        summary=(
            "Steam table values from the IAPWS-IF97 industrial formulation: specific volume, density, "
            "enthalpy, entropy and heat capacity of compressed water and superheated steam from pressure and "
            "temperature, or saturated liquid and vapour properties (and wet steam with a quality) from "
            "pressure or temperature alone."
        ),
        keywords=(
            "steam table",
            "IAPWS-IF97",
            "saturated steam enthalpy",
            "superheated steam properties",
            "latent heat of steam",
            "水蒸气性质",
            "饱和蒸汽焓",
            "过热蒸汽",
        ),
        inputs=(
            Param(
                "pressure",
                "Absolute pressure. Alone, it gives saturation properties at that pressure.",
                unit="kPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature. Alone, it gives saturation properties at that temperature.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "quality",
                "Dryness fraction x of wet steam (mass of vapour over total mass). Optional, saturation only.",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("enthalpy", "Specific enthalpy.", "kJ/kg", "h"),
            Output("specific_volume", "Specific volume.", "m**3/kg", "v"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("entropy", "Specific entropy.", "kJ/(kg*K)", "s"),
            Output("isobaric_heat_capacity", "Specific heat capacity at constant pressure.", "kJ/(kg*K)", "c_p"),
            Output("saturation_temperature", "Saturation temperature at the pressure.", "degC", "T_sat"),
            Output("saturation_pressure", "Saturation pressure, absolute.", "kPa", "p_sat"),
            Output("superheat", "Temperature above saturation; negative for subcooled water.", "K", "ΔT_sh"),
            Output("phase_is_vapour", "1 for steam, 0 for liquid water.", "1"),
            Output("liquid_enthalpy", "Enthalpy of saturated liquid.", "kJ/kg", "h_f"),
            Output("vapour_enthalpy", "Enthalpy of saturated vapour.", "kJ/kg", "h_g"),
            Output("evaporation_enthalpy", "Latent heat of evaporation.", "kJ/kg", "h_fg"),
            Output("liquid_specific_volume", "Specific volume of saturated liquid.", "m**3/kg", "v_f"),
            Output("vapour_specific_volume", "Specific volume of saturated vapour.", "m**3/kg", "v_g"),
            Output("liquid_entropy", "Entropy of saturated liquid.", "kJ/(kg*K)", "s_f"),
            Output("vapour_entropy", "Entropy of saturated vapour.", "kJ/(kg*K)", "s_g"),
        ),
        formulas=(
            "g/(R·T) = γ(π, τ)",
            "v = (R·T/p)·π·γ_π",
            "h = R·T·τ·γ_τ",
            "s = R·(τ·γ_τ − γ)",
            "c_p = −R·τ²·γ_ττ",
            "h = h_f + x·h_fg",
        ),
        assumptions=(
            "γ is the dimensionless Gibbs energy of IF97: region 1 for liquid (π = p/16.53 MPa, τ = 1386 K/T), "
            "region 2 for vapour (π = p/1 MPa, τ = 540 K/T) with ideal-gas and residual parts.",
            "Saturation pressure and temperature come from the region 4 equation; saturated liquid uses "
            "region 1 and saturated vapour region 2 at that point.",
            "Enthalpy and entropy use the IF97 reference: internal energy and entropy of saturated liquid "
            "are zero at the triple point.",
        ),
        limitations=(
            "Covers liquid water from 0.01 °C to 350 °C up to 100 MPa, steam up to 800 °C, and saturation up "
            "to 350 °C (16.53 MPa). The near-critical region 3 and the high-temperature region 5 are not "
            "included.",
            "Viscosity and thermal conductivity are not returned (mechanical/P-122 gives liquid water "
            "viscosity up to 150 °C).",
            "Metastable states (subcooled vapour, superheated liquid) are not covered.",
        ),
        sources=(IF97,),
        related=("mechanical/P-122", "mechanical/P-902", "mechanical/P-401"),
        formula=_formula,
    )
)
