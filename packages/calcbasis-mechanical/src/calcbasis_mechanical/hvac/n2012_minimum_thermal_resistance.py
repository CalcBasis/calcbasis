"""mechanical/N-2012 — smallest resistance an envelope may have."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50019_MIN_RESISTANCE

CALC_ID = "mechanical/N-2012"


def _formula(v, ctx):
    rise = v["indoor_temperature"] - v["outdoor_temperature"]
    if rise <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The room has to be warmer than the design temperature of the envelope.",
            hint="Give a room temperature above the outdoor design temperature of the envelope.",
        )
    inner = 1.0 / v["inner_film"]
    minimum = v["factor"] * v["correction"] * rise * inner / v["allowed_drop"]
    out = {
        "minimum_resistance": minimum,
        "maximum_transmittance": 1.0 / minimum,
        "inner_resistance": inner,
    }
    actual = v["actual_resistance"]
    if actual is not None:
        out["margin"] = actual - minimum
        out["meets"] = 1.0 if actual >= minimum else 0.0
        out["surface_temperature"] = v["indoor_temperature"] - rise * v["correction"] * inner / actual
        if actual < minimum:
            ctx.warn(
                "below_minimum",
                "The construction is below the smallest resistance of clause 5.1.6, so its inner surface may "
                "run with water.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Smallest heat transfer resistance of the envelope of a heated industrial building (GB 50019 clause 5.1.6)"
        ),
        version="1.0.0",
        summary=(
            "Smallest heat transfer resistance that the envelope of a heated industrial building may have after "
            "clause 5.1.6 of GB 50019, which keeps the inner surface warm enough that it does not run with water "
            "and does not chill the people near it, with the correction factor of the envelope, the temperature "
            "drop the room allows at the surface and the inner film of the surface."
        ),
        keywords=(
            "minimum thermal resistance",
            "condensation on the inner surface",
            "envelope of a heated building",
            "inner surface film",
            "maximum heat transfer coefficient",
            "最小传热阻",
            "围护结构防结露",
            "内表面换热",
            "温差修正系数",
            "传热系数限值",
        ),
        inputs=(
            Param(
                "indoor_temperature",
                "Winter design temperature of the room. Clause 5.1.6 takes the temperature at the work place in a room under 4 m, the mean of the room for a wall in a taller one and the temperature under the roof for a roof.",
                unit="degC",
                symbol="t_n",
                hard_min=-20.0,
                hard_max=45.0,
                default=18.0,
                default_reason="a usual workshop",
            ),
            Param(
                "outdoor_temperature",
                "Winter outdoor design temperature of the envelope from table 5.1.6-2, which goes by the thermal inertia D of the construction: the heating design temperature where D is above 6, the lowest daily mean where D is 1.5 or less, and a mixture in between.",
                unit="degC",
                symbol="t_e",
                hard_min=-60.0,
                hard_max=20.0,
            ),
            Param(
                "correction",
                "Correction factor of table 5.1.6-3: 1.00 for a wall, a roof or a floor that meets the air outside, 0.90 over an unheated space open to the air, 0.60 or 0.50 next to an unheated stair, 0.75, 0.60 or 0.40 over an unheated cellar, 0.70 or 0.40 next to an unheated room and 0.30 at an expansion joint.",
                unit="1",
                symbol="α",
                hard_min=0.0,
                hard_max=1.2,
                default=1.0,
                default_reason="a wall, a roof or a floor that meets the air outside",
            ),
            Param(
                "allowed_drop",
                "Temperature drop the room allows between its air and the inner surface, from table 5.1.6-4: 7.0 for a wall and 5.5 for a roof in a dry auxiliary building, 10.0 and 8.0 in a dry workshop, 8.0 and 7.0 at ordinary humidity, 12.0 for a workshop that gives off more than 23 W per m³ at a humidity of 50 % or less, and the difference to the dew point in a damp room.",
                unit="K",
                symbol="Δt_y",
                hard_min=0.5,
                hard_max=30.0,
                default=7.0,
                default_reason="a wall of a dry auxiliary building",
            ),
            Param(
                "inner_film",
                "Heat transfer coefficient of the inner surface from table 5.1.6-5: 8.7 for a wall, a floor or a smooth ceiling, and 7.6 for a ceiling with ribs standing more than 0.3 of their spacing out.",
                unit="W/(m**2*K)",
                symbol="α_n",
                hard_min=1.0,
                hard_max=50.0,
                default=8.7,
                default_reason="a wall, a floor or a smooth ceiling",
            ),
            Param(
                "factor",
                "Correction factor k of clause 5.1.6: 0.95 for a wall of brick or stone, 0.60 for an outer door and 1 for everything else.",
                unit="1",
                symbol="k",
                hard_min=0.1,
                hard_max=1.5,
                default=1.0,
                default_reason="everything but masonry walls and outer doors",
            ),
            Param(
                "actual_resistance",
                "Heat transfer resistance the construction really has, to check it. Leave it out not to check.",
                unit="m**2*K/W",
                symbol="R_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_resistance", "Smallest resistance the envelope may have.", "m**2*K/W", "R_min"),
            Output(
                "maximum_transmittance", "Largest heat transfer coefficient that goes with it.", "W/(m**2*K)", "K_max"
            ),
            Output("inner_resistance", "Resistance of the inner film.", "m**2*K/W", "R_n"),
            Output(
                "surface_temperature",
                "Temperature the inner surface reaches with the resistance the construction really has.",
                "degC",
                "t_i",
            ),
            Output("margin", "Resistance of the construction less the smallest one allowed.", "m**2*K/W", "R_d"),
            Output("meets", "1 when the construction reaches the smallest resistance, 0 when it does not.", "1", "m"),
        ),
        formulas=(
            "R_min = k·α·(t_n − t_e)/(Δt_y·α_n)",
            "R_min = k·α·(t_n − t_e)·R_n/Δt_y, with R_n = 1/α_n",
            "K_max = 1/R_min",
            "t_i = t_n − (t_n − t_e)·α·R_n/R_o",
        ),
        assumptions=(
            "The heat flows straight through the construction and the room is at its design temperature.",
            (
                "The inner film is the one of table 5.1.6-5, which already holds the radiation to the other surfaces "
                "of the room."
            ),
            ("The surface temperature is worked out for the construction as a whole, not for a thermal bridge in it."),
        ),
        limitations=(
            (
                "This is the floor the standard sets against condensation and cold surfaces. The energy codes ask for "
                "far more resistance than this, and the larger of the two governs."
            ),
            (
                "Clause 5.1.6 leaves windows, balcony doors and roof lights out; they are covered by the window rules "
                "of the energy codes."
            ),
            (
                "In a damp room the allowed drop is the difference between the room temperature and its dew point, "
                "which has to be worked out from the humidity before it is handed in here."
            ),
            (
                "The thermal inertia D that picks the outdoor temperature out of table 5.1.6-2 is not worked out "
                "here. Use mechanical/H-1104 or the thermal design code for it."
            ),
        ),
        sources=(GB_50019_MIN_RESISTANCE,),
        related=(
            "mechanical/N-2001",
            "mechanical/N-2004",
            "mechanical/N-2003",
            "mechanical/N-2013",
        ),
        formula=_formula,
    )
)
