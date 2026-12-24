"""mechanical/C-6210 — Allowable driving and design stresses of a driven pile (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive

CALC_ID = "mechanical/C-6210"
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    kind = v["pile_type"]
    needs = {
        "steel": ("yield_strength",),
        "filled_pipe": ("yield_strength", "concrete_strength", "steel_area", "concrete_area"),
        "prestressed": ("concrete_strength", "prestress"),
        "reinforced": ("concrete_strength", "yield_strength"),
        "timber": (),
    }[kind]
    lost = [n for n in needs if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input", f"{CALC_ID}: this pile needs {', '.join(lost)}.", hint="See the text of the inputs."
        )
    fy, fc, fpe = v["yield_strength"], v["concrete_strength"], v["prestress"]
    result = {}
    if kind in ("steel", "filled_pipe"):
        design = (0.33 if v["load_tests"] == "confirmed" and kind == "steel" else 0.25) * fy
        push = pull = 0.9 * fy
    elif kind == "prestressed":
        design, push = 0.33 * fc - 0.27 * fpe, 0.85 * fc - fpe
        pull = fpe + (0.0 if v["environment"] == "corrosive" else 0.25 * math.sqrt(fc))
        if min(design, push) <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the prestress uses up the whole concrete strength.",
                hint="prestress is the stress in the concrete after losses, usually 5 to 10 MPa.",
            )
        if fpe < 5.0 * (1.0 - 1e-9):
            ctx.warn("low_prestress", "The prestress is usually more than 5 MPa.")
    elif kind == "reinforced":
        design, push, pull = 0.33 * fc, 0.85 * fc, 0.7 * fy
    else:
        design = v["timber_stress"]
        push = pull = 3.0 * design
    if kind in ("prestressed", "reinforced") and fc < 34.5 * (1.0 - 1e-6):
        ctx.warn("weak_concrete", "The table asks for a concrete strength of at least 34.5 MPa (5 ksi).")
    result |= {"design_stress": design, "driving_compression": push, "driving_tension": pull}
    if v["steel_area"] is not None or v["concrete_area"] is not None:
        if (
            kind == "steel"
            and v["steel_area"] is None
            or kind in ("prestressed", "reinforced", "timber")
            and v["concrete_area"] is None
        ):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give the area that carries the load.",
                hint="steel_area for steel piles, concrete_area for the gross section of concrete and timber piles.",
            )
        if kind == "steel":
            carried = design * v["steel_area"]
        elif kind == "filled_pipe":
            carried = design * v["steel_area"] + 0.4 * fc * v["concrete_area"]
        else:
            carried = design * v["concrete_area"]
        result["design_load"] = carried / 10.0
    uses = {}
    if v["compression_stress"] is not None:
        uses["compression_use"] = 100.0 * v["compression_stress"] / push
    if v["tension_stress"] is not None:
        uses["tension_use"] = 100.0 * v["tension_stress"] / pull
    if any(use > 100.0 * (1.0 + 1e-9) for use in uses.values()):
        ctx.warn(
            "overstressed", "The hammer may damage the pile. Change the hammer, its stroke, the cushion or the pile."
        )
    result |= uses
    if v["blows"] is not None:
        good = 30.0 <= v["blows"] <= 144.0
        result["blows_ok"] = float(good)
        if not good:
            ctx.warn("blow_count", "The blow count for the needed resistance should lie between 30 and 144 per 0.3 m.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Allowable driving and design stresses of a driven pile (FHWA)",
        version="1.0.0",
        summary="Largest stresses that a steel, concrete or timber pile may see in service and while it is driven, with a check of the wave equation results and the blow count.",
        keywords=(
            "hammer break concrete pile",
            "can the hammer break my pile",
            "damage of a concrete pile by the hammer",
            "打桩把桩打坏",
            "driving stress",
            "pile driveability",
            "allowable pile stress",
            "wave equation",
            "blow count",
            "prestressed pile",
            "steel pile",
            "timber pile",
            "打入应力",
            "锤击应力",
            "可打性",
            "桩身容许应力",
            "预应力混凝土桩",
            "波动方程",
        ),
        inputs=(
            Param(
                "pile_type",
                "Kind of pile: H-pile or unfilled pipe; pipe filled with concrete; precast prestressed; precast with ordinary bars; timber.",
                kind="choice",
                choices=("steel", "filled_pipe", "prestressed", "reinforced", "timber"),
            ),
            positive("yield_strength", "Yield strength of the steel, or of the bars.", "MPa", "f_y", False),
            positive("concrete_strength", "Cylinder strength of the concrete at 28 days.", "MPa", "f_c", False),
            positive("prestress", "Prestress in the concrete after losses.", "MPa", "f_pe", False),
            Param(
                "load_tests",
                "Steel H-piles and unfilled pipes: confirmed when damage is unlikely and load tests prove the pile.",
                kind="choice",
                choices=("none", "confirmed"),
                default="none",
                default_reason="the lower design stress",
            ),
            Param(
                "environment",
                "Prestressed: normal, or severely corrosive.",
                kind="choice",
                choices=("normal", "corrosive"),
                default="corrosive",
                default_reason="the lower tension limit",
            ),
            positive(
                "timber_stress",
                "Timber: allowable design stress of the species, 5.5 to 8.3 MPa.",
                "MPa",
                "σ_a",
                default=5.5,
                default_reason="the lowest value of Table 9-11",
            ),
            positive("steel_area", "Area of the steel, for the design load.", "cm**2", "A_s", False),
            positive(
                "concrete_area",
                "Area of the concrete inside a pipe, or gross area of a concrete or timber pile.",
                "cm**2",
                "A_c",
                False,
            ),
            not_negative(
                "compression_stress",
                "Largest compression while driving, from a wave equation analysis or a dynamic test.",
                "MPa",
                "σ_dc",
                False,
            ),
            not_negative("tension_stress", "Largest tension while driving.", "MPa", "σ_dt", False),
            not_negative("blows", "Blows per 0.3 m (1 ft) at the needed resistance.", "1", "N_b", False),
        ),
        outputs=(
            Output("design_stress", "Allowable stress in service; for a filled pipe on the steel.", "MPa", "σ_d"),
            Output("driving_compression", "Allowable compression while driving.", "MPa", "σ_c"),
            Output("driving_tension", "Allowable tension while driving; for ordinary bars on the bars.", "MPa", "σ_t"),
            Output("compression_use", "Use of the compression limit.", "percent", "η_c"),
            Output("tension_use", "Use of the tension limit.", "percent", "η_t"),
            Output("design_load", "Axial load that the design stress allows.", "kN", "P_d"),
            Output("blows_ok", "1 when the blow count is within 30 and 144.", "1", "k_b"),
        ),
        formulas=(
            "steel: σ_d = 0.25·f_y, with load tests 0.33·f_y; σ_c = σ_t = 0.9·f_y",
            "filled pipe: P_d = 0.25·f_y·A_s + 0.40·f_c·A_c",
            "prestressed: σ_d = 0.33·f_c − 0.27·f_pe",
            "prestressed: σ_c = 0.85·f_c − f_pe, σ_t = f_pe + 0.25·√f_c; corrosive: σ_t = f_pe",
            "ordinary bars: σ_d = 0.33·f_c, σ_c = 0.85·f_c, σ_t = 0.7·f_y",
            "timber: σ_c = σ_t = 3·σ_a",
            "η_c = σ_dc/σ_c, η_t = σ_dt/σ_t",
        ),
        assumptions=(
            "Stresses count on the steel, or on the gross section of a concrete or timber pile.",
            "The pile is driven at its head with a cap and cushion that spread the blow evenly.",
        ),
        limitations=(
            SCOPE,
            "These are limits for the material only. The soil and buckling can govern the load.",
            "The stresses while driving have to come from a wave equation analysis or a dynamic test; this calculation does not find them.",
            "For ordinary reinforced piles the tension limit is a stress in the bars, so give tension_stress for the bars as well.",
        ),
        sources=(fhwa_soils("9.9.7, 9.9.8, Table 9-11", "Limits of the stresses and range of the blow count."),),
        related=(
            "mechanical/C-6211",
            "mechanical/C-6202",
            "mechanical/C-6203",
            "mechanical/C-6808",
        ),
        formula=_formula,
    )
)
