"""Shared parts of G-1001 and G-1002: load effects, basic combinations of ASCE 7-02 and their extremes."""

from __future__ import annotations

from calcbasis import CalcError, Output, Param

from ..loads._asce7_02 import warn_edition
from ._en1990 import worst

SINGLE = {
    "F": "fluid_effect",
    "H": "earth_pressure_effect",
    "T": "self_straining_effect",
    "L": "live_effect",
    "Lr": "roof_live_effect",
    "S": "snow_effect",
    "R": "rain_effect",
    "Fa": "flood_effect",
    "Di": "ice_effect",
    "Wi": "wind_on_ice_effect",
}
CODE_TEXT = "Number of the governing combination; 10 is added with flood and 20 with ice"


def _values(v):
    """Possible effects of each load; one load can have two, such as wind from either side."""
    out = {key: tuple(x for x in (v[name],) if x is not None) for key, name in SINGLE.items()}
    out["W"] = tuple(x for x in (v["wind_effect"], v["wind_effect_reverse"]) if x is not None)
    quake, back = v["seismic_effect"], v["seismic_effect_reverse"]
    if quake is None and back is not None:
        quake, back = back, None
    out["E"] = () if quake is None else (quake, -quake if back is None else back)
    return out


def extremes(v, ctx, calc_id, combinations):
    """Largest and smallest effect over combinations(t, v), a list of (code, factor on D, effect of the other loads)."""
    if v["flood_effect"] is not None and v["flood_zone"] is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: flood_effect needs flood_zone, which sets the load factors. No result is returned.",
            hint="Enter v_or_coastal_a or noncoastal_a.",
        )
    values = _values(v)
    dead = v["dead_effect"]
    out = {}
    for sign, side in ((1.0, "maximum"), (-1.0, "minimum")):
        # A load that relieves is taken as not acting; the dead load always acts.
        t = {key: worst(x, sign) if x else 0.0 for key, x in values.items()}
        found = [(factor * sign * dead + other, -code) for code, factor, other in combinations(t, v)]
        value, code = max(found)
        out[f"{side}_effect"] = sign * value + 0.0
        out[f"{side}_combination"] = -code
    if not any(values.values()):
        ctx.warn("dead_only", "No load other than the dead load was given.")
    if min(dead, out["minimum_effect"]) < 0.0 < max(dead, out["maximum_effect"]):
        ctx.warn("sign_reversal", "The effect changes sign between combinations; check the member for both directions.")
    if v["wind_effect"] is not None and v["wind_effect_reverse"] is None:
        ctx.warn(
            "one_wind_direction",
            "Only one wind effect was given. Wind from the opposite side or uplift can govern: enter it as "
            "wind_effect_reverse. It is not taken as the opposite of wind_effect.",
        )
    warn_edition(ctx)
    return out


def _effect(name, description, symbol):
    return Param(name, description, symbol=symbol, required=False)


DEAD = Param("dead_effect", "Effect of the dead load, with its sign.", symbol="D")
OTHERS = (
    _effect("live_effect", "Effect of the floor live load, with its sign.", "L"),
    _effect("roof_live_effect", "Effect of the roof live load.", "L_r"),
    _effect("snow_effect", "Effect of snow.", "S"),
    _effect("rain_effect", "Effect of rain.", "R"),
    _effect("wind_effect", "Effect of wind.", "W"),
    _effect(
        "wind_effect_reverse",
        "Effect of wind from the opposite side or of uplift. Left out, it is not considered.",
        "W_2",
    ),
    _effect("seismic_effect", "Earthquake effect E, horizontal and vertical parts together.", "E"),
    _effect(
        "seismic_effect_reverse", "Earthquake effect in the other direction. Left out, it is the opposite of E.", "E_2"
    ),
    _effect("fluid_effect", "Effect of fluids with well-defined pressures and maximum heights.", "F"),
    _effect("earth_pressure_effect", "Effect of earth, ground water or bulk material pressure.", "H"),
    _effect("self_straining_effect", "Effect of temperature, settlement or shrinkage.", "T"),
    _effect("flood_effect", "Effect of flood.", "F_a"),
    Param(
        "flood_zone",
        "Flood zone, for the flood load factors.",
        kind="choice",
        choices=("v_or_coastal_a", "noncoastal_a"),
        required=False,
    ),
    _effect("ice_effect", "Effect of the weight of atmospheric ice.", "D_i"),
    _effect("wind_on_ice_effect", "Effect of wind on the ice-covered structure.", "W_i"),
)


def outputs(what):
    return (
        Output("maximum_effect", f"Largest {what}.", "1", "Q_max"),
        Output("minimum_effect", f"Smallest {what}.", "1", "Q_min"),
        Output("maximum_combination", f"{CODE_TEXT}, for the largest.", "1", "N_1", intermediate=True),
        Output("minimum_combination", f"{CODE_TEXT}, for the smallest.", "1", "N_2", intermediate=True),
    )


ASSUMPTIONS = (
    "Effects are linear in the loads, so they can be added.",
    "A load that relieves is taken as not acting, except the dead load. Wind and earthquake do not act together.",
    "Fluid and earth pressure act only in the combinations where the 2002 edition prints them.",
)
