"""mechanical/U-5109 — tube diameter and coolant temperature of a cooled tubular reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import GAS_CONSTANT, ZERO, one_of, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5109"


SAFE_TUBES = Source(
    title="Safe design of cooled tubular reactors for exothermic, multiple reactions; parallel reactions I, Chemical "
    "Engineering Science 39 (1984) pages 235 to 244",
    publisher="K. R. Westerterp and K. J. Ptasiński, University of Twente",
    license_status="method_cited",
    section="Equations 20 to 35",
    url="https://ris.utwente.nl/ws/files/6737758/Westerterp84safe.pdf",
    note="Read as page images for both criteria; the relations were derived again.",
)


def _formula(v, ctx):
    ep, ex = (1000.0 * v[n] / GAS_CONSTANT for n in ("wanted_energy", "unwanted_energy"))
    if ex <= ep:
        raise scope_error(
            CALC_ID,
            "the unwanted reaction must have the higher activation energy.",
            "Otherwise a hot reactor is the selective one and this method does not apply.",
        )
    base, cold = v["reference_temperature"] + ZERO, v["coolant_temperature"] + ZERO
    kp, kx = v["wanted_constant"], v["unwanted_constant"]
    if one_of(CALC_ID, v, ("allowed_ratio", "allowed_temperature")) == "allowed_ratio":
        inverse = 1.0 / base - math.log(v["allowed_ratio"] * kp / kx) / (ex - ep)
        if inverse <= 1.0 / 5000.0:
            raise scope_error(CALC_ID, "the allowed ratio is never reached.", "Give allowed_temperature instead.")
        hot = 1.0 / inverse
    else:
        hot = v["allowed_temperature"] + ZERO
    if hot <= cold:
        raise scope_error(
            CALC_ID,
            f"the coolant is not below the highest allowed temperature of {hot - ZERO:.1f} °C.",
            "Lower coolant_temperature or allow more of the unwanted reaction.",
        )

    def rates(t: float) -> tuple[float, float]:
        z = 1.0 / base - 1.0 / t
        if max(abs(ep * z), abs(ex * z)) > 600.0:
            raise scope_error(CALC_ID, "a rate constant leaves the range of numbers.", "Check the temperatures.")
        return kp * math.exp(ep * z), kx * math.exp(ex * z)

    hot_p, hot_x = rates(hot)
    cold_p, cold_x = rates(cold)
    c, hp, hx = v["concentration"], 1000.0 * v["wanted_heat"], 1000.0 * v["unwanted_heat"]
    heat = c * (hot_p * hp + hot_x * hx)
    strict = 4.0 * v["heat_transfer"] * (hot - cold) / heat
    rise = c * hp / (1000.0 * v["gas_capacity"])
    s = cold_x / cold_p
    part = 1.0 - (hot - cold) / rise * (1.0 + s) / (1.0 + s * hx / hp)
    out = {
        "safe_diameter": 1000.0 * strict,
        "hot_temperature": hot - ZERO,
        "hot_ratio": hot_x / hot_p,
        "adiabatic_rise": rise,
        "hot_heat": heat / 1e6,
        "length_ratio": (hot_p + hot_x) / (cold_p + cold_x),
        "coolant_ratio": s,
    }
    if part > 0.0:
        out["largest_diameter"] = 1000.0 * strict / part
    else:
        ctx.warn("no_limit", "Even without cooling the start of the reaction does not lead to the highest temperature.")
    if out["length_ratio"] > 5.0:
        ctx.warn("long_tubes", "The tube gets very long: the source keeps the length ratio at 3 to 5.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooled tubular reactor: largest tube without runaway and with good selectivity",
        version="1.0.0",
        summary=(
            "Largest tube diameter of a cooled reactor with a wanted and an unwanted exothermic reaction side by "
            "side, so that the hot spot stays below the temperature that the selectivity allows, by the criteria "
            "of Westerterp and Ptasiński."
        ),
        keywords=(
            "tube diameter runaway",
            "hot spot criterion",
            "multitubular reactor",
            "parametric sensitivity",
            "coolant temperature",
            "selectivity partial oxidation",
            "Westerterp",
            "列管式反应器",
            "管径",
            "飞温",
            "热点温度",
            "参数敏感性",
            "冷却温度",
            "选择性",
        ),
        inputs=(
            positive(
                "concentration",
                "Reactant at the inlet, per volume of gas at the conditions of the reactor.",
                "mol/m**3",
                "C_0",
            ),
            positive(
                "wanted_constant",
                "First order rate constant of the wanted reaction per bed volume at the reference temperature.",
                "1/s",
                "k_P",
            ),
            positive("wanted_energy", "Activation energy of the wanted reaction.", "kJ/mol", "E_P"),
            positive("wanted_heat", "Heat released by the wanted reaction.", "kJ/mol", "h_P"),
            positive(
                "unwanted_constant",
                "First order rate constant of the unwanted reaction per bed volume at the reference temperature.",
                "1/s",
                "k_X",
            ),
            positive(
                "unwanted_energy",
                "Activation energy of the unwanted reaction; above that of the wanted one.",
                "kJ/mol",
                "E_X",
            ),
            positive("unwanted_heat", "Heat released by the unwanted reaction.", "kJ/mol", "h_X"),
            temperature("reference_temperature", "Temperature at which the rate constants hold.", "t_r"),
            temperature("coolant_temperature", "Temperature of the coolant, also of the feed.", "t_K"),
            positive(
                "allowed_ratio",
                "Highest allowed ratio of unwanted to wanted rate at the hot spot.",
                "1",
                "S_a",
                required=False,
            ),
            temperature(
                "allowed_temperature", "Highest allowed temperature; replaces the ratio.", "t_a", required=False
            ),
            positive(
                "heat_transfer", "Overall heat transfer coefficient from the bed to the coolant.", "W/(m**2*K)", "U"
            ),
            positive("gas_capacity", "Density times specific heat capacity of the gas.", "kJ/(m**3*K)", "ρ·c_p"),
        ),
        outputs=(
            Output("largest_diameter", "Largest tube diameter, second criterion.", "mm", "d_2"),
            Output(
                "safe_diameter",
                (
                    "Largest tube diameter, first and stricter criterion: it holds for any feed temperature up to the "
                    "limit."
                ),
                "mm",
                "d_1",
            ),
            Output("hot_temperature", "Highest allowed temperature.", "degC", "t_h"),
            Output("hot_ratio", "Unwanted over wanted rate at this temperature.", "1", "S_h"),
            Output("adiabatic_rise", "Adiabatic temperature rise by the wanted reaction alone.", "delta_degC", "Δ t_P"),
            Output(
                "hot_heat",
                "Heat release per bed volume at the inlet concentration and the highest temperature.",
                "MW/m**3",
                "q_h",
            ),
            Output(
                "length_ratio",
                "Reactor length at the coolant temperature over that at the highest temperature.",
                "1",
                "n_L",
            ),
            Output("coolant_ratio", "Unwanted over wanted rate at the coolant temperature.", "1", "S_K"),
        ),
        formulas=(
            "k(T) = k_r·exp[(E/R)·(1/T_r − 1/T)], S = k_X/k_P, S(T_h) = S_a",
            "d_1 = 4·U·(T_h − T_K)/q_h, q_h = C_0·[k_P·h_P + k_X·h_X] at T_h",
            "d_2 = d_1/{1 − [(T_h − T_K)/Δt_P]·(1 + S_K)/(1 + S_K·h_X/h_P)}, Δt_P = C_0·h_P/(ρ·c_p)",
            "n_L = [k_P + k_X]_h/[k_P + k_X]_K",
        ),
        assumptions=(
            (
                "Both reactions are of first order in the same reactant and give off heat. Plug flow, one temperature "
                "over the cross-section, constant coolant temperature, constant gas velocity and properties."
            ),
            "The feed enters at the coolant temperature for the second criterion.",
        ),
        limitations=(
            (
                "Not for rate laws with adsorption or orders other than one: the source warns that the method fails "
                "there."
            ),
            (
                "Tubes with a radial temperature profile: use the overall coefficient of the bed, which contains the "
                "resistance inside it."
            ),
            (
                "The source recommends a length ratio of 3 to 5; above that the tube gets very long and the "
                "selectivity gains little."
            ),
        ),
        sources=(
            SAFE_TUBES,
            own(
                "Both criteria in dimensional form",
                "The first holds where the cooling at the highest temperature carries away the heat of the feed; the second where the first slope of the temperature over the conversion stays below the line to the curve of the maxima.",
            ),
        ),
        related=(
            "mechanical/U-5101",
            "mechanical/U-5103",
            "mechanical/U-5112",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
