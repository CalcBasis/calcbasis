"""mechanical/M-1409 — viscosity index of an oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1409"
ASTM = Source(
    title="ASTM D2270-10, Standard Practice for Calculating Viscosity Index from Kinematic Viscosity at 40 and 100 °C",
    publisher="ASTM International, 2010",
    license_status="cite_only",
    section="5.2, equations 1 to 8",
    url="https://cdn.standards.iteh.ai/samples/75457/5a4cdbbab901435d8ba1a56b2b56badc/ASTM-D2270-10.pdf",
    note="Read in the public sample. The table of L and H for oils of 2 to 70 mm²/s at 100 °C is not reproduced; its two values are "
    "inputs. The examples of the practice are verification cases.",
)


def _formula(v, ctx):
    warm, hot, low, high = v["viscosity_40"], v["viscosity_100"], v["reference_low"], v["reference_high"]
    if warm <= hot:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the oil would be thicker at 100 °C ({hot:g} mm²/s) than at 40 °C ({warm:g} mm²/s).",
            hint="Check whether viscosity_40 and viscosity_100 are exchanged.",
        )
    if hot > 70.0:
        if low is not None or high is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: above 70 mm²/s at 100 °C the reference values follow from equations.",
                hint="Leave out reference_low and reference_high.",
            )
        low, high = 0.8353 * hot**2 + 14.67 * hot - 216.0, 0.1684 * hot**2 + 11.85 * hot - 97.0
    elif low is None or high is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: up to 70 mm²/s at 100 °C the reference viscosities L and H come from table 1 of ASTM D2270 or ISO 2909.",
            hint=f"Read L and H at {hot:g} mm²/s and give them as reference_low and reference_high.",
        )
    if not hot < high < low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: L = {low:g} and H = {high:g} mm²/s do not fit an oil of {hot:g} mm²/s at 100 °C.",
            hint="L (index 0) must be larger than H (index 100), and both larger than viscosity_100.",
        )
    out = {"low_reference": low, "high_reference": high}
    if warm >= high:
        index = 100.0 * (low - warm) / (low - high)
    else:
        out["exponent"] = n = math.log(high / warm) / math.log(hot)
        index = (10.0**n - 1.0) / 0.00715 + 100.0
    out |= {"viscosity_index": index, "viscosity_ratio": warm / hot}
    if index < 0.0:
        ctx.warn(
            "negative_index",
            "The index is below 0: the oil thins out more than the worst reference oil. Check the values.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity index of an oil",
        version="1.0.0",
        summary="Viscosity index of a lubricating oil from its kinematic viscosity at 40 °C and 100 °C by ASTM D2270 (ISO 2909).",
        keywords=(
            "viscosity index",
            "ASTM D2270",
            "ISO 2909",
            "VI of oil",
            "kinematic viscosity 40 100",
            "multigrade oil",
            "粘度指数",
            "黏度指数",
            "润滑油 VI",
            "粘温性能",
            "40 度和 100 度粘度",
        ),
        inputs=(
            positive("viscosity_40", "Kinematic viscosity at 40 °C.", "mm**2/s", "U"),
            Param(
                "viscosity_100",
                "Kinematic viscosity at 100 °C.",
                unit="mm**2/s",
                symbol="Y",
                hard_min=2.0,
            ),
            optional(
                "reference_low",
                "Viscosity at 40 °C of the reference oil of index 0 with the same viscosity at 100 °C (L in table 1). Needed up to 70 mm²/s.",
                "mm**2/s",
                "L_t",
            ),
            optional("reference_high", "The same for the reference oil of index 100 (H in table 1).", "mm**2/s", "H_t"),
        ),
        outputs=(
            Output("viscosity_index", "Viscosity index; reports round it to a whole number.", "1", "VI"),
            Output("low_reference", "Reference viscosity of index 0.", "mm**2/s", "L"),
            Output("high_reference", "Reference viscosity of index 100.", "mm**2/s", "H"),
            Output("viscosity_ratio", "Viscosity at 40 °C over that at 100 °C.", "1", "U/Y"),
            Output("exponent", "Exponent for an index above 100.", "1", "N", intermediate=True),
        ),
        formulas=(
            "Y > 70: L = 0.8353·Y² + 14.67·Y − 216, H = 0.1684·Y² + 11.85·Y − 97",
            "Y ≤ 70: L, H from table 1 of the practice",
            "U ≥ H: VI = 100·(L − U)/(L − H)",
            "U < H: N = (lg H − lg U)/lg Y, VI = (10^N − 1)/0.00715 + 100",
        ),
        assumptions=("Both viscosities are measured values of the same oil, in mm²/s (cSt).",),
        limitations=(
            "The practice does not cover oils below 2 mm²/s at 100 °C.",
            "The index says nothing about the oil under high pressure or high shear.",
        ),
        sources=(ASTM,),
        related=("mechanical/F-1106", "mechanical/M-1415"),
        formula=_formula,
    )
)
