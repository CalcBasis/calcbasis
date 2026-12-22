"""mechanical/M-6104 — tension of V-belts by pressing on the span."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-6104"
PRESSED = Source(
    title="Force that presses a taut belt span down in its middle",
    license_status="own_derivation",
    note="The two halves of the span pull at the pressing point, each with the tension T' at the slope f/√((l/2)² + f²). Pressing makes the belt "
    "longer by 2·√((l/2)² + f²) − l, which raises the tension by EA over the belt length.",
)


def _formula(v, ctx):
    span = v["span_length"]
    dip = v["deflection"] if v["deflection"] is not None else 0.016 * span
    if dip > 0.1 * span:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a deflection of {dip:g} mm on a span of {span:g} mm is too large for a tension test.",
            hint="Press by about 16 mm per metre of span.",
        )
    half = math.hypot(span / 2.0, dip)
    stretch = 2.0 * half - span
    stiff = 0.0
    if v["belt_stiffness"] is not None or v["belt_length"] is not None:
        need(CALC_ID, v, "the pull from pressing", "belt_stiffness", "belt_length")
        if v["belt_length"] < 2.0 * span:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the belt is shorter than its two spans.",
                hint="Give the whole length of the belt as belt_length and one free span as span_length.",
            )
        stiff = v["belt_stiffness"] * 1e3 * stretch / v["belt_length"]
    if exactly_one(CALC_ID, v, "span_tension", "test_force") == "span_tension":
        pull = v["span_tension"]
        press = 2.0 * (pull + stiff) * dip / half
    else:
        press = v["test_force"]
        pull = press * half / (2.0 * dip) - stiff
        if pull <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stiffness of the belt alone takes more than {press:g} N; the belt is slack.",
                hint="Tension the belt first, or check deflection and belt_stiffness.",
            )
    belts = whole(CALC_ID, v["belt_count"], "the number of belts", 1)
    out = {
        "test_force_result": press,
        "span_tension_result": pull,
        "deflection_used": dip,
        "stiffness_part": 200.0 * stiff * dip / half / press,
        "total_tension": belts * pull,
        "shaft_load": 2.0 * belts * pull * math.sin(math.radians(v["wrap_angle"]) / 2.0),
    }
    if v["new_belt_factor"] is not None:
        out["new_belt_force"] = 2.0 * (v["new_belt_factor"] * pull + stiff) * dip / half
    if v["mass_per_belt"] is not None:
        out["span_frequency"] = math.sqrt(pull / v["mass_per_belt"]) / (2.0 * span / 1e3)
    wanted = v["wanted_tension"]
    if wanted is not None:
        out["tension_share"] = 100.0 * pull / wanted
        if pull < wanted * (1.0 - 1e-9):
            ctx.warn(
                "belt_too_loose",
                f"The tension of {pull:.4g} N per belt is below the {wanted:g} N wanted. Tighten the belts.",
            )
        out["wanted_test_force"] = 2.0 * (wanted + stiff) * dip / half
    return out


register(
    Calculation(
        id=CALC_ID,
        name="V-belt tensioning by deflection force",
        version="1.0.0",
        summary="Force that presses a V-belt span down by a set amount at the right tension, or the tension from a measured force, with the "
        "vibration frequency of the span and the load on the shaft.",
        keywords=(
            "V-belt tension test",
            "belt deflection force",
            "belt tension measurement",
            "V-belt tensioning",
            "DIN 2218",
            "V带张紧",
            "V带初拉力",
            "挠度法张紧",
            "三角带张紧力测量",
            "皮带下压量",
        ),
        inputs=(
            positive("span_length", "Length of the free belt between the pulleys.", "mm", "l"),
            optional(
                "span_tension",
                "Tension of one belt at rest, for example from mechanical/M-6005. Give this or test_force.",
                "N",
                "F_0",
            ),
            optional("test_force", "Measured force in the middle of the span of one belt.", "N", "F_p"),
            optional(
                "deflection", "Deflection in the middle of the span. Left out, 16 mm per metre of span.", "mm", "f"
            ),
            optional("belt_stiffness", "Pull of one belt per unit of stretch, EA, from the belt maker.", "kN", "EA"),
            optional("belt_length", "Whole length of the belt.", "mm", "L"),
            positive(
                "belt_count",
                "Number of belts side by side.",
                None,
                "z",
                required=False,
                default=1.0,
                default_reason="one belt",
            ),
            Param(
                "wrap_angle",
                "Arc of contact on the pulley whose shaft load is wanted.",
                unit="deg",
                symbol="β",
                default=180.0,
                default_reason="equal pulleys",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            optional("mass_per_belt", "Mass of one belt per length, for the frequency.", "kg/m", "q"),
            optional("wanted_tension", "Tension wanted in one belt, to compare a measured force with.", "N", "F_w"),
            Param(
                "new_belt_factor",
                "Factor on the tension for new belts, which settle in the first hours, from the belt maker.",
                symbol="k_n",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("test_force_result", "Force in the middle of the span of one belt.", "N", "F_p"),
            Output("span_tension_result", "Tension of one belt at rest.", "N", "F_0"),
            Output("deflection_used", "Deflection in the middle of the span.", "mm", "f"),
            Output("wanted_test_force", "Force that belongs to the wanted tension.", "N", "F_pw"),
            Output("new_belt_force", "Force for new belts.", "N", "F_pn"),
            Output("tension_share", "Tension over the wanted one.", "percent", "p"),
            Output("span_frequency", "Frequency of the span after a tap.", "Hz", "f_1"),
            Output("shaft_load", "Load of all belts on the shaft at rest.", "N", "F_s"),
            Output("total_tension", "Tension of all belts together, in one span.", "N", "F_z"),
            Output("stiffness_part", "Part of the force that comes from stretching the belt.", "percent", "c"),
        ),
        formulas=(
            "a = √((l/2)² + f²), f = 0.016·l where it is not given",
            "ΔF = EA·(2·a − l)/L",
            "F_p = 2·(F_0 + ΔF)·f/a, F_0 = F_p·a/(2·f) − ΔF",
            "F_pw = 2·(F_w + ΔF)·f/a, F_pn = 2·(k_n·F_0 + ΔF)·f/a",
            "F_s = 2·z·F_0·sin(β/2), F_z = z·F_0, f_1 = √(F_0/q)/(2·l)",
            "p = F_0/F_w, c = 2·ΔF·f/(a·F_p)",
        ),
        assumptions=(
            "The belt bends easily; its bending stiffness, which matters for short spans, is left out.",
            "The pulleys stand still and the belt slides around them, so that its whole length shares the stretch.",
        ),
        limitations=(
            "The tension itself comes from the power of the drive; see mechanical/M-6005.",
            "On short spans of thick belts measure with the data of the belt maker.",
            "DIN 2218 was not read; its test uses the same principle.",
        ),
        sources=(PRESSED,),
        related=("mechanical/M-6005", "mechanical/M-6007", "mechanical/M-6103"),
        formula=_formula,
    )
)
