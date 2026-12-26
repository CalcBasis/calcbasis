"""mechanical/Z-1101 — flow of bulk material: mass, volume, load per metre and transit time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW, density, one_of

CALC_ID = "mechanical/Z-1101"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("mass_flow", "volume_flow", "line_load", "stream_section"))
    speed, density_ = v["speed"], v["bulk_density"]
    if given == "mass_flow":
        load = v["mass_flow"] / 3.6 / speed
    elif given == "volume_flow":
        load = v["volume_flow"] * density_ / 3600.0 / speed
    elif given == "line_load":
        load = v["line_load"]
    else:
        load = v["stream_section"] * density_
    out = {
        "conveyed_mass": 3.6 * load * speed,
        "conveyed_volume": 3600.0 * load * speed / density_,
        "load_per_length": load,
        "stream_area": load / density_,
    }
    if v["length"] is not None:
        out["transit_time"] = v["length"] / speed
        out["material_on_conveyor"] = load * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow of bulk material: mass, volume, load per metre and transit time",
        version="1.0.0",
        summary="Turns mass flow, volume flow, load per metre or stream section of a steady stream on a conveyor into each other, with the time on the way and the material on the conveyor.",
        keywords=(
            "conveyor mass flow",
            "tonnes per hour to cubic metres per hour",
            "load per metre of belt",
            "material on the conveyor",
            "residence time on a conveyor",
            "输送量换算",
            "每米物料质量",
            "停留时间",
            "散料流量",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Mass flow. Give exactly one of the four flow inputs.",
                unit="t/h",
                symbol="Q_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_flow",
                "Volume flow of the loose material.",
                unit="m**3/h",
                symbol="Q_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load",
                "Mass of material per metre of conveyor.",
                unit="kg/m",
                symbol="m_G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stream_section",
                "Cross section of the stream.",
                unit="m**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            density(),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "length",
                "Length of the conveyor.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("conveyed_mass", "Mass flow.", "t/h", "Q_m"),
            Output("conveyed_volume", "Volume flow.", "m**3/h", "Q_v"),
            Output("load_per_length", "Mass per metre of conveyor.", "kg/m", "m_G"),
            Output("stream_area", "Cross section of the stream.", "m**2", "A"),
            Output("transit_time", "Time from one end to the other.", "s", "t"),
            Output("material_on_conveyor", "Material on the running conveyor.", "kg", "M"),
        ),
        formulas=(
            "Q_v = 3600·A·V, Q_m = Q_v·ρ/1000",
            "m_G = ρ·A = Q_m/(3.6·V)",
            "t = L/V, M = m_G·L",
        ),
        assumptions=("The stream is steady and the material moves as fast as the conveyor.",),
        limitations=(
            "On chutes, vibrating and screw conveyors the material is slower than the machine: use its own mean speed.",
        ),
        sources=(FLOW,),
        related=(
            "mechanical/Z-1102",
            "mechanical/Z-2006",
            "mechanical/M-6313",
            "mechanical/M-7307",
        ),
        formula=_formula,
    )
)
