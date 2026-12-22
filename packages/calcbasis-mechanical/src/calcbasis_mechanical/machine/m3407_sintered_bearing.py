"""mechanical/M-3407 — load check of an oil-impregnated sintered bearing (IS 3980)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-3407"
IS_3980 = Source(
    title="IS 3980:1982, Porous metal powder oil-impregnated bearings (first revision)",
    publisher="Indian Standards Institution, 1982",
    license_status="cite_only",
    section="Appendix A, A-3 to A-6 and table 7",
    url="https://law.resource.org/pub/in/bis/S01/is.3980.1982.pdf",
    note="Permissible pressures against speed for the lowest density range, given there as a general guide.",
)
# speed limit in m/s, pressure in MPa for copper base and iron base
STEPS = ((0.25, 14.0, 21.6), (0.5, 3.5, 4.9), (0.75, 2.5, 2.9), (1.0, 1.75, 2.2))
RESTING = {"static": (35.0, 100.0), "slow_intermittent": (21.0, 49.0)}


def _formula(v, ctx):
    d, length, load = v["bore"], v["length"], v["load"]
    column = 0 if v["material"] == "copper_base" else 1
    speed = math.pi * d * v["speed"] / 60000.0
    running = v["running"]
    pressure = load / (d * length)
    if running == "static":
        if speed > 0.0:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the bearing is called static but turns at {v['speed']:g} r/min.",
                hint="Set speed to zero, or choose slow_intermittent or continuous.",
            )
        allowed = RESTING[running][column]
    elif speed == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a running bearing needs a speed.",
            hint="Give speed in r/min, or choose static.",
        )
    elif running == "slow_intermittent":
        if speed > 0.125 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {speed:.3g} m/s is too fast for slow and intermittent running.",
                hint="Choose continuous above 0.125 m/s.",
            )
        allowed = RESTING[running][column]
    else:
        row = next((s for s in STEPS if speed <= s[0] * (1.0 + 1e-9)), None)
        allowed = 1.77 / speed if row is None else row[1 + column]
    out = {
        "pressure": pressure,
        "allowable_pressure": allowed,
        "utilization": pressure / allowed,
        "allowable_load": allowed * d * length,
        "required_length": length * pressure / allowed,
        "sliding_speed": speed,
        "pv_value": pressure * speed,
        "length_ratio": length / d,
    }
    if pressure > allowed * (1.0 + 1e-9):
        ctx.warn(
            "overloaded", "The pressure is above the guide value. Use a longer or larger bearing, or a denser material."
        )
    if v["ambient_temperature"] > 80.0:
        ctx.warn("too_hot", "Above 80 °C the standard asks to consult the maker. The oil ages and runs out.")
    if length / d > 2.0:
        ctx.warn("long_bearing", "The bearing is long for its bore. Bending of the shaft loads its edges.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sintered oil-impregnated bearing: pressure and speed",
        version="1.0.0",
        summary="Pressure, sliding speed and pv value of a self-lubricating sintered bronze or iron bearing, with the pressure allowed at this "
        "speed and the load it can carry.",
        keywords=(
            "sintered bearing",
            "oil impregnated bearing",
            "oilite bushing",
            "porous bronze bearing",
            "self-lubricating bushing",
            "pv value sintered bronze",
            "powder metal bearing",
            "含油轴承",
            "粉末冶金轴承",
            "烧结轴承",
            "自润滑铜套",
            "铜套 pv 值",
        ),
        inputs=(
            positive("load", "Radial load on the bearing.", "N", "F"),
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("length", "Length of the bearing.", "mm", "L"),
            Param("speed", "Speed of the shaft; zero for a static load.", unit="rpm", symbol="n", hard_min=0.0),
            Param(
                "material",
                "Material: copper base (sintered bronze) or iron base.",
                kind="choice",
                choices=("copper_base", "iron_base"),
                default="copper_base",
                default_reason="usual sintered bronze, smaller pressure",
            ),
            Param(
                "running",
                "Way of running.",
                kind="choice",
                choices=("continuous", "slow_intermittent", "static"),
                default="continuous",
                default_reason="hardest case for the oil film",
            ),
            Param(
                "ambient_temperature",
                "Temperature around the bearing.",
                unit="degC",
                symbol="T",
                default=20.0,
                default_reason="room temperature",
            ),
        ),
        outputs=(
            Output("pressure", "Mean pressure on the projected area.", "MPa", "p"),
            Output("allowable_pressure", "Guide value of the pressure at this speed.", "MPa", "p_zul"),
            Output("utilization", "Pressure over its guide value.", "1", "p/p_zul"),
            Output("allowable_load", "Load at the guide value.", "N", "F_zul"),
            Output("required_length", "Least length for the load.", "mm", "L_req"),
            Output("sliding_speed", "Sliding speed.", "m/s", "v"),
            Output("pv_value", "Pressure times speed.", "MPa*m/s", "pv"),
            Output("length_ratio", "Length over bore.", "1", "L/d", intermediate=True),
        ),
        formulas=(
            "p = F/(d·L), v = π·d·n/60000, pv = p·v",
            "copper base: p_zul = 14, 3.5, 2.5, 1.75 MPa up to v = 0.25, 0.5, 0.75, 1 m/s",
            "iron base: p_zul = 21.6, 4.9, 2.9, 2.2 MPa up to v = 0.25, 0.5, 0.75, 1 m/s",
            "above 1 m/s: p_zul = 1.77/v, v in m/s",
            "slow and intermittent: 21 or 49 MPa; static: 35 or 100 MPa",
            "F_zul = p_zul·d·L, L_req = F/(d·p_zul)",
        ),
        assumptions=(
            "Lowest density range of the material, ground shaft, rigid housing, steady load.",
            "Continuous running below 0.125 m/s takes the value of the step up to 0.25 m/s; the table has a gap there.",
        ),
        limitations=(
            "A general guide. The data of the maker go first.",
            "Take less for stop and start, swinging motion, shock, high speed, great heat or cold and rough shafts.",
            "The warning for a length above twice the bore is ours. Fits: H7/f7 or H8/f8 by A-6 of the standard.",
        ),
        sources=(IS_3980,),
        related=("mechanical/M-3404", "mechanical/M-3409", "mechanical/M-1418"),
        formula=_formula,
    )
)
