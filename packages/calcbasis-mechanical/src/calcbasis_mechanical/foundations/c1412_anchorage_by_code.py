"""mechanical/C-1412 — Anchorage and lap length of ribbed bars (Eurocode 2, ACI, IS 456, Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import (
    INCH,
    PSI,
    SCOPE_CODES,
    YIELD_STRENGTH,
    aci318,
    check_range,
    code_param,
    en1992,
    en_mean_tension,
    hk_concrete,
    is456,
    root_psi,
    strength_param,
)
from ._gb import positive

CALC_ID = "mechanical/C-1412"
# design bond stress of IS 456, 26.2.1.1, for plain bars in tension in M20 to M40, MPa
_IS_BOND = (1.2, 1.4, 1.5, 1.7, 1.9)


def _en1992(v, d, f, fy, share):
    tension = 0.7 * min(en_mean_tension(f), en_mean_tension(60.0)) / 1.5
    bond = 2.25 * (0.7 if v["position"] == "top" else 1.0) * min(1.0, (132.0 - d) / 100.0) * tension
    basic = d / 4.0 * share * fy / 1.15 / bond
    sides = [x for x in (v["cover"], None if v["spacing"] is None else v["spacing"] / 2.0) if x is not None]
    around = min(sides) if len(sides) == 2 else 0.0
    straight = min(max(1.0 - 0.15 * (around - d) / d, 0.7), 1.0)
    bent = min(max(1.0 - 0.15 * (around - 3.0 * d) / d, 0.7), 1.0) * (0.7 if around > 3.0 * d else 1.0)
    lapped = min(max(math.sqrt(v["lap_share"] / 25.0), 1.0), 1.5)
    least = max(0.3 * basic, 10.0 * d, 100.0)
    least_lap = max(0.3 * lapped * basic, 15.0 * d, 200.0)
    return {
        "bond_stress": bond,
        "basic_length": basic,
        "anchorage_length": max(straight * basic, least),
        "bent_length": max(bent * basic, least),
        "compression_length": max(basic, 10.0 * d, 100.0),
        "lap_length": max(straight * lapped * basic, least_lap),
        "compression_lap": max(lapped * basic, least_lap),
        "lap_factor": lapped,
    }


def _aci318(v, d, f, fy, share):
    root, steel, bar = root_psi(f), fy / PSI, d / INCH
    cover, spacing = v["cover"], v["spacing"]
    around = 1.0
    if cover is not None and spacing is not None:
        around = min((min(cover + d / 2.0, (spacing + d) / 2.0)) / d, 2.5)
    epoxy = 1.0
    if v["coating"] == "epoxy":
        wide = cover is not None and spacing is not None and cover >= 3.0 * d and spacing >= 6.0 * d
        epoxy = 1.2 if wide else 1.5
    place = min((1.3 if v["position"] == "top" else 1.0) * epoxy, 1.7)
    basic = 3.0 / 40.0 * steel / root * place * (0.8 if bar <= 0.7501 else 1.0) / around * bar
    class_a = share <= 0.5 * (1.0 + 1e-9) and v["lap_share"] <= 50.0 * (1.0 + 1e-9)
    hook = 1200.0 * bar / root * steel / 60000.0 * share * (1.2 if v["coating"] == "epoxy" else 1.0)
    short = max(0.02 * bar * steel / root, 0.0003 * bar * steel) * share
    lap = max((0.0005 * steel if steel <= 60000.0 * (1.0 + 1e-3) else 0.0009 * steel - 24.0) * bar, 12.0)
    lapped = 1.0 if class_a else 1.3
    return {
        "basic_length": basic * INCH,
        "anchorage_length": max(basic * share, 12.0) * INCH,
        "bent_length": max(hook, 8.0 * bar, 6.0) * INCH,
        "compression_length": max(short, 8.0) * INCH,
        "lap_length": max(lapped * max(basic, 12.0), 12.0) * INCH,
        "compression_lap": lap * (4.0 / 3.0 if f / PSI < 3000.0 * (1.0 - 1e-3) else 1.0) * INCH,
        "lap_factor": lapped,
    }


def _lap_factor(v, d):
    """Factor of IS 456, 26.2.5.1, and of the Hong Kong code, 8.7.3.2."""
    cover, spacing = v["cover"], v["spacing"]
    upper = v["position"] == "top" and (cover is None or cover < 2.0 * d)
    close = spacing is None or spacing < max(75.0, 6.0 * d)
    return 2.0 if upper and close else 1.4 if upper or close else 1.0


def _is456(v, d, f, fy, share):
    if f < 20.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: IS 456 gives bond stresses from M20 on.", hint="Use at least M20 concrete."
        )
    bond = 1.6 * _IS_BOND[int((min(f, 40.0) - 20.0) / 5.0 + 1e-9)]
    length = d * 0.87 * fy * share / (4.0 * bond)
    factor = _lap_factor(v, d)
    return {
        "bond_stress": bond,
        "basic_length": length,
        "anchorage_length": length,
        "bent_length": max(length - 8.0 * d, 0.0),
        "compression_length": length / 1.25,
        "lap_length": factor * max(length, 30.0 * d),
        "compression_lap": max(length / 1.25, 24.0 * d),
        "lap_factor": factor,
    }


def _hk2013(v, d, f, fy, share):
    bond = 0.50 * math.sqrt(min(f, 60.0))
    length = 0.87 * fy * d / (4.0 * bond)
    short = 0.87 * fy * d / (4.0 * 0.63 * math.sqrt(min(f, 60.0)))
    factor = _lap_factor(v, d)
    least = max(15.0 * d, 300.0)
    return {
        "bond_stress": bond,
        "basic_length": length,
        "anchorage_length": length,
        "compression_length": short,
        "lap_length": max(factor * length, least),
        "compression_lap": max(1.25 * short, least),
        "lap_factor": factor,
    }


_RULES = {"en1992": _en1992, "aci318_95": _aci318, "is456": _is456, "hk2013": _hk2013}


def _formula(v, ctx):
    code, f, fy, d = v["code"], v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range(code, f, fy, CALC_ID)
    if v["coating"] == "epoxy" and code != "aci318_95":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: only ACI 318-95 has a factor for epoxy among these codes.",
            hint="Choose coating none, or take the factor from the approval of the bars.",
        )
    share = v["stress_share"] / 100.0
    result = _RULES[code](v, d, f, fy, share)
    if share < 1.0:
        if code == "hk2013":
            ctx.warn(
                "not_reduced",
                "The Hong Kong lengths are for the full strength of the bar. They are not reduced for extra steel.",
            )
        else:
            ctx.warn(
                "reduced_for_stress", "The lengths are cut for extra steel. In earthquake design keep the full length."
            )
    thickest = {"en1992": 32.0, "aci318_95": 36.0, "is456": 36.0, "hk2013": 40.0}[code]
    if d > thickest:
        ctx.warn("no_lap", f"Bars above {thickest:.0f} mm need special rules for laps. Weld them or use couplers.")
    result["length_in_diameters"] = result["anchorage_length"] / d
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage and lap length of ribbed bars (Eurocode 2, ACI, IS 456, Hong Kong)",
        version="1.0.0",
        summary="Anchorage of a straight ribbed bar in tension and in compression, length with a bend, and lap lengths, to four codes.",
        keywords=(
            "development length",
            "anchorage length",
            "lap splice length",
            "lbd",
            "ld",
            "bond stress",
            "hook",
            "钢筋锚固长度",
            "搭接长度",
            "欧标锚固",
            "美标锚固长度",
            "印度标准锚固",
            "香港守则锚固",
            "粘结应力",
        ),
        inputs=(
            code_param(),
            positive(
                "bar_diameter",
                "Diameter of the ribbed bar.",
                "mm",
                "φ",
                hard_max=60.0,
                range_reason="thicker bars are not in the codes",
            ),
            strength_param(),
            YIELD_STRENGTH,
            Param(
                "position",
                "Place of the bar when the concrete is cast. Top bars have more than about 300 mm of fresh concrete below them.",
                kind="choice",
                choices=("bottom", "top"),
                default="bottom",
                default_reason="the main steel of a footing lies at the bottom",
            ),
            positive(
                "cover",
                "Smallest clear cover of the bar. Give cover and spacing to use the shorter lengths they allow.",
                "mm",
                "c",
                False,
            ),
            positive("spacing", "Clear distance to the next bar, or between neighbouring laps.", "mm", "a", False),
            Param(
                "coating",
                "Coating of the bar (ACI only).",
                kind="choice",
                choices=("none", "epoxy"),
                default="none",
                default_reason="most bars have no coating",
            ),
            Param(
                "stress_share",
                "Steel area that is needed over the area that is provided.",
                unit="percent",
                symbol="r_s",
                default=100.0,
                default_reason="the bar is used to its full strength",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "lap_share",
                "Part of the bars that is lapped at one place (EN 1992 and ACI).",
                unit="percent",
                symbol="ρ_1",
                default=100.0,
                default_reason="all bars are lapped at one place, the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("anchorage_length", "Anchorage length of a straight bar in tension.", "mm", "l_b"),
            Output("length_in_diameters", "Anchorage length over the bar diameter.", "1", "l_b/φ"),
            Output(
                "bent_length",
                "Length for a bar in tension with a standard bend of 90° at its end, up to the outside of the bend. For IS 456 the straight length before the bend.",
                "mm",
                "l_h",
            ),
            Output("compression_length", "Anchorage length of a bar in compression.", "mm", "l_c"),
            Output("lap_length", "Lap of bars in tension.", "mm", "l_0"),
            Output("compression_lap", "Lap of bars in compression.", "mm", "l_0c"),
            Output(
                "basic_length",
                "Length before the least values and before the gain from cover (EN 1992) or from extra steel (ACI).",
                "mm",
                "l_r",
            ),
            Output(
                "bond_stress", "Design bond stress of the ribbed bar in tension. ACI works without it.", "MPa", "f_bd"
            ),
            Output("lap_factor", "Factor for the lap in tension.", "1", "α_6"),
        ),
        formulas=(
            "EN 1992, IS 456, Hong Kong: l_r = φ/4·σ_s/f_bd",
            "EN 1992: f_bd = 2.25·η_1·η_2·f_ctd, l_b = α_2·l_r, l_0 = α_2·α_6·l_r",
            "EN 1992: α_2 = 1 − 0.15·(c_d − φ)/φ, 0.7 to 1, c_d = min(c, a/2), α_6 = √(ρ_1/25)",
            "ACI: l_r = 3/40·f_yk/√f_ck·α·β·γ/((c + K)/φ)·φ in psi, l_b = r_s·l_r ≥ 12 in",
            "ACI: l_h = 1200·φ/√f_ck·f_yk/60000·r_s, l_0 = 1.0 or 1.3·l_r",
            "IS 456: f_bd = 1.6·τ_bd, σ_s = 0.87·f_yk·r_s, l_0 = α_6·max(l_b, 30·φ)",
            "Hong Kong: f_bd = 0.50·√f_ck, f_ck ≤ 60, σ_s = 0.87·f_yk, l_0 = α_6·l_b ≥ 300 mm",
        ),
        assumptions=(
            "If cover or spacing is missing, the bars are taken as close together or near the surface, the safe side.",
            "No gain from cross bars or from pressure across the bar.",
            "IS 456 and Hong Kong: α_6 is 1.4 for a top bar with a cover below 2·φ, 1.4 for laps closer than 75 mm or 6·φ, and 2.0 for both.",
        ),
        limitations=(
            SCOPE_CODES,
            "Normal-weight concrete. Bundled bars, earthquake design and welded fabric need other rules.",
            "For a corner bar with a cover below 2·φ, IS 456 and Hong Kong also ask for the factor for close laps: leave spacing out.",
            "IS 456: laps in members in direct tension need twice the anchorage length.",
            "Bends do not help a bar in compression, and the concrete inside the bend may need its own check.",
            "ACI: the length with a bend is without the shorter values for thick cover or ties.",
        ),
        sources=(
            en1992("8.4.2 to 8.4.4, 8.7.3 and Tables 8.2 and 8.3", "Anchorage and laps."),
            aci318("12.1 to 12.3, 12.5, 12.15 and 12.16", "Development and splices."),
            is456("26.2.1, 26.2.2 and 26.2.5.1", "Development length and laps."),
            hk_concrete("8.4.4, 8.4.5 and 8.7.3", "Anchorage and laps."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/C-1411",
            "mechanical/C-4106",
        ),
        formula=_formula,
    )
)
