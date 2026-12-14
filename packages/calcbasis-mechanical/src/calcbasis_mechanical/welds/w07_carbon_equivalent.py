"""mechanical/W-07 — carbon equivalents of steel and preheat temperature (EN 1011-2 method B)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-07"

IIW_CE = Source(
    title="International Institute of Welding carbon equivalent CE(IIW), as used in EN 1011-2 "
    "(Welding — Recommendations for welding of metallic materials — Part 2: Arc welding of ferritic steels), method A",
    publisher="IIW / CEN",
    license_status="method_cited",
    note="Formula cited. Preheat diagrams of method A are not reproduced and not evaluated here.",
)
EN_1011_2_B = Source(
    title="EN 1011-2, Welding — Recommendations for welding of metallic materials — Part 2: Arc welding of ferritic "
    "steels, method B (carbon equivalent CET and preheat temperature formula)",
    publisher="CEN",
    license_status="method_cited",
    note="CET formula, combined preheat formula and their stated ranges of validity are cited and restated; "
    "no text, diagrams or tables are reproduced.",
)
ITO_BESSYO = Source(
    title="Y. Ito and K. Bessyo, Weldability formula of high strength steels related to heat-affected zone cracking "
    "(cracking parameter Pcm), IIW Doc. IX-576-68",
    publisher="IIW",
    year=1968,
    license_status="method_cited",
    note="Formula cited.",
)

# (input name, symbol, required, soft_min, soft_max, hard_max)
_ELEMENTS = (
    ("carbon", "C", True, 0.05, 0.32, 1.0),
    ("manganese", "Mn", True, 0.50, 1.90, 3.0),
    ("silicon", "Si", False, None, 0.80, 2.0),
    ("chromium", "Cr", False, None, 1.50, 3.0),
    ("molybdenum", "Mo", False, None, 0.75, 2.0),
    ("vanadium", "V", False, None, 0.18, 1.0),
    ("nickel", "Ni", False, None, 2.50, 5.0),
    ("copper", "Cu", False, None, 0.70, 2.0),
    ("boron", "B", False, None, 0.005, 0.05),
)
_PREHEAT_INPUTS = ("plate_thickness", "hydrogen_content", "heat_input")


def _formula(v, ctx):
    omitted = [symbol for name, symbol, *_ in _ELEMENTS if v[name] is None]
    if omitted:
        ctx.warn(
            "elements_assumed_zero",
            "Not given and counted as 0 %: " + ", ".join(omitted) + ". Residual amounts of these elements raise the "
            "carbon equivalents; use the values of the mill certificate (ladle analysis) where available.",
        )
    c, mn, si, cr, mo, vanadium, ni, cu, b = (v[name] or 0.0 for name, *_ in _ELEMENTS)
    ce = c + mn / 6.0 + (cr + mo + vanadium) / 5.0 + (ni + cu) / 15.0
    cet = c + (mn + mo) / 10.0 + (cr + cu) / 20.0 + ni / 40.0
    pcm = c + si / 30.0 + (mn + cu + cr) / 20.0 + ni / 60.0 + mo / 15.0 + vanadium / 10.0 + 5.0 * b
    out = {"ce_iiw": ce, "cet": cet, "pcm": pcm}

    given = [name for name in _PREHEAT_INPUTS if v[name] is not None]
    if given and len(given) < len(_PREHEAT_INPUTS):
        missing = [name for name in _PREHEAT_INPUTS if v[name] is None]
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the preheat temperature needs plate_thickness, hydrogen_content and heat_input together; "
            "missing: " + ", ".join(missing) + ".",
            hint="Add the missing input(s), or omit all three to get the carbon equivalents only.",
            details={"missing": missing},
        )
    if given:
        if not 0.2 <= cet <= 0.5:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: CET = {cet:.3f} % is outside 0.2 % to 0.5 %, the range "
                "for which the EN 1011-2 method B preheat formula is valid. No result is returned.",
                hint="Omit plate_thickness, hydrogen_content and heat_input to get the carbon equivalents only, and "
                "determine preheat for this steel by another qualified method or from the steel maker's data.",
                details={"violations": ["CET must be between 0.2 % and 0.5 % for the preheat formula"]},
            )
        d, hd, q = (v[name] for name in _PREHEAT_INPUTS)
        preheat = 697.0 * cet + 160.0 * math.tanh(d / 35.0) + 62.0 * hd**0.35 + (53.0 * cet - 32.0) * q - 328.0
        out["preheat_temperature"] = preheat
        if preheat <= 20.0:
            ctx.warn(
                "no_preheat_indicated",
                f"The formula gives {preheat:.0f} °C, at or below room temperature: no preheat is indicated by this "
                "method, provided the parts are dry and not colder than about 20 °C.",
            )
    elif ce > 0.45:
        ctx.warn(
            "high_carbon_equivalent",
            f"CE(IIW) = {ce:.2f} %. Steels above about 0.45 % are commonly treated as needing preheat and "
            "low-hydrogen practice. Give plate_thickness, hydrogen_content and heat_input to estimate a preheat "
            "temperature, or use the steel maker's recommendation.",
        )
    return out


def _element(name: str, symbol: str, required: bool, soft_min, soft_max, hard_max: float) -> Param:
    return Param(
        name,
        f"{name.capitalize()} content ({symbol}) in percent by mass, for example "
        + ('"0.18 %"' if name == "carbon" else '"0.3 %"')
        + (". " if required else ". Optional: counted as 0 % if omitted, with a warning. ")
        + "The unit must be written; a bare number is refused.",
        unit="percent",
        symbol=symbol,
        required=required,
        hard_min=0.0,
        hard_max=hard_max,
        soft_min=soft_min,
        soft_max=soft_max,
        range_reason="The carbon-equivalent formulas are for unalloyed, fine-grain and low-alloy steels; "
        "EN 1011-2 states CET for "
        + (f"{soft_min:g} to {soft_max:g}" if soft_min is not None else f"up to {soft_max:g}")
        + f" % {symbol}.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Carbon equivalents and preheat temperature",
        version="1.0.0",
        summary=(
            "Carbon equivalents of a steel from its chemical composition: CE (IIW), CET (EN 1011-2 method B) and "
            "Pcm (Ito-Bessyo). If plate thickness, weld-metal hydrogen content and heat input are also given, "
            "returns the preheat temperature from the EN 1011-2 method B formula to avoid hydrogen (cold) cracking. "
            "For unalloyed, fine-grain and low-alloy ferritic steels; not for stainless steels. A guide for "
            "welding-procedure planning, not a replacement for a qualified welding procedure."
        ),
        keywords=(
            "carbon equivalent",
            "CE",
            "CEV",
            "CET",
            "Pcm",
            "preheat",
            "preheat temperature",
            "weldability",
            "cold cracking",
            "hydrogen cracking",
            "EN 1011-2",
            "碳当量",
            "预热温度",
            "焊接性",
            "冷裂纹",
        ),
        inputs=(
            *(_element(*element) for element in _ELEMENTS),
            Param(
                "plate_thickness",
                "Plate thickness d. Optional: give it together with hydrogen_content and heat_input to get the "
                "preheat temperature.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=10.0,
                hard_max=90.0,
                range_reason="The EN 1011-2 method B preheat formula is valid for 10 mm to 90 mm.",
            ),
            Param(
                "hydrogen_content",
                "Diffusible hydrogen content of the weld metal HD, in ml per 100 g of deposited metal. It depends on "
                "the consumable and its condition; no default.",
                unit="ml/100g",
                symbol="HD",
                required=False,
                hard_min=1.0,
                hard_max=20.0,
                range_reason="The EN 1011-2 method B preheat formula is valid for 1 to 20 ml/100 g.",
            ),
            Param(
                "heat_input",
                "Heat input Q of the welding process per unit length of weld (arc energy times thermal efficiency).",
                unit="kJ/mm",
                symbol="Q",
                required=False,
                hard_min=0.5,
                hard_max=4.0,
                range_reason="The EN 1011-2 method B preheat formula is valid for 0.5 to 4.0 kJ/mm.",
            ),
        ),
        outputs=(
            Output("ce_iiw", "Carbon equivalent CE (IIW), also written CEV.", "percent", "CE"),
            Output("cet", "Carbon equivalent CET (EN 1011-2 method B).", "percent", "CET"),
            Output("pcm", "Cracking parameter Pcm (Ito-Bessyo).", "percent", "Pcm"),
            Output(
                "preheat_temperature",
                "Preheat temperature from the method B formula (only when thickness, hydrogen content and heat input "
                "are given). Values at or below room temperature mean no preheat is indicated.",
                "degC",
                "T_p",
            ),
        ),
        formulas=(
            "CE = C + Mn/6 + (Cr + Mo + V)/5 + (Ni + Cu)/15",
            "CET = C + (Mn + Mo)/10 + (Cr + Cu)/20 + Ni/40",
            "Pcm = C + Si/30 + (Mn + Cu + Cr)/20 + Ni/60 + Mo/15 + V/10 + 5·B",
            "T_p = 697·CET + 160·tanh(d/35) + 62·HD^0.35 + (53·CET − 32)·Q − 328   "
            "(T_p in °C, CET in %, d in mm, HD in ml/100 g, Q in kJ/mm)",
        ),
        assumptions=(
            "Composition in percent by mass; elements not given are counted as zero (with a warning).",
            "The preheat formula assumes residual stresses up to the yield strength of the parent and weld metal, "
            "as in EN 1011-2 method B; it gives the temperature needed to avoid hydrogen cracking only.",
            "The CET of the parent metal governs. If the weld metal has a higher CET, EN 1011-2 requires the "
            "preheat to be based on the weld metal; that comparison is not made here.",
        ),
        limitations=(
            "Preheat by formula only for CET 0.2 % to 0.5 %, thickness 10 mm to 90 mm, hydrogen 1 to 20 ml/100 g and "
            "heat input 0.5 to 4.0 kJ/mm; outside these ranges no preheat temperature is returned.",
            "Method A of EN 1011-2 (preheat from CE with diagrams) is not implemented; only CE itself is returned.",
            "No interpass temperature limits, post-heating, or lamellar-tearing and solidification-cracking checks.",
            "Does not replace a qualified welding procedure specification or the steel maker's recommendations.",
        ),
        sources=(EN_1011_2_B, IIW_CE, ITO_BESSYO),
        related=("mechanical/W-04", "mechanical/W-05"),
        formula=_formula,
    )
)
