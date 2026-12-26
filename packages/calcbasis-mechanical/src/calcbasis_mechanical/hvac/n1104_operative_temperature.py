"""mechanical/N-1104 — operative temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import COMFORT_CODE, ISO_7730_NEW, ISO_7730_OLD, NPTEL_COMFORT, degrees, missing, positive

CALC_ID = "mechanical/N-1104"


def _formula(v, ctx):
    ta, tr, method = v["air_temperature"], v["radiant_temperature"], v["method"]
    if method == "coefficients":
        hc, hr = v["convection_coefficient"], v["radiation_coefficient"]
        if hc is None or hr is None:
            raise missing(CALC_ID, "this method needs both coefficients.", "Give h_c and h_r.")
        weight = hc / (hc + hr)
    else:
        velocity = v["air_velocity"]
        if velocity is None:
            raise missing(CALC_ID, "this method needs the air velocity.", "In still rooms it is 0.1 m/s or less.")
        if method == "weights":
            weight = 0.5 if velocity < 0.2 else 0.6 if velocity < 0.6 else 0.7
        else:
            root = (10.0 * velocity) ** 0.5
            weight = root / (1.0 + root)
    to = weight * ta + (1.0 - weight) * tr
    return {"operative_temperature": to, "air_weight": weight, "difference": to - ta}


register(
    Calculation(
        id=CALC_ID,
        name="Operative temperature of a room",
        version="1.0.0",
        summary=(
            "One temperature that stands for the air and the surfaces around a person: weighted by the air "
            "velocity after ISO 7730, by the root of the velocity, or by the coefficients of convection and "
            "radiation."
        ),
        keywords=(
            "operative temperature",
            "resultant temperature",
            "radiant and air temperature average",
            "room temperature with cold walls",
            "操作温度",
            "作用温度",
            "体感室温",
        ),
        inputs=(
            degrees("air_temperature", "Temperature of the air.", "t_a", -20.0, 80.0),
            degrees("radiant_temperature", "Mean radiant temperature, see mechanical/N-1102.", "t_r", -20.0, 100.0),
            Param(
                "method",
                "weights: steps by air velocity (ISO 7730). root: smooth function of the velocity. coefficients: from h_c and h_r.",
                kind="choice",
                choices=("weights", "root", "coefficients"),
                default="weights",
                default_reason="the simple rule of the standard",
            ),
            Param(
                "air_velocity",
                "Velocity of the air at the person, for weights and root.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_max=1.0,
                range_reason="the rules cover 0 to 1 m/s",
                required=False,
            ),
            positive(
                "convection_coefficient",
                "Coefficient of convection, for coefficients.",
                "W/(m**2*K)",
                "h_c",
                required=False,
            ),
            positive(
                "radiation_coefficient",
                "Coefficient of radiation, for coefficients.",
                "W/(m**2*K)",
                "h_r",
                required=False,
            ),
        ),
        outputs=(
            Output("operative_temperature", "Operative temperature.", "degC", "t_o"),
            Output("air_weight", "Weight of the air temperature.", "1", "A_w"),
            Output("difference", "Operative temperature minus air temperature.", "delta_degC", "Δt_o"),
        ),
        formulas=(
            "t_o = A_w·t_a + (1 − A_w)·t_r",
            "A_w = 0.5 (v_a < 0.2), 0.6 (0.2 ≤ v_a < 0.6), 0.7 (0.6 ≤ v_a ≤ 1.0 m/s) (weights)",
            "A_w = √(10·v_a)/[1 + √(10·v_a)] (root)",
            "A_w = h_c/(h_c + h_r) (coefficients)",
            "Δt_o = t_o − t_a",
        ),
        assumptions=("The person exchanges heat with the surroundings as with one enclosure of even temperature.",),
        limitations=(
            "With steps the result jumps at 0.2 and 0.6 m/s.",
            "Humidity, clothing and activity are not part of it: the comfort follows from mechanical/N-1101.",
        ),
        sources=(
            ISO_7730_OLD,
            ISO_7730_NEW,
            COMFORT_CODE,
            NPTEL_COMFORT,
        ),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1102",
            "mechanical/N-1106",
        ),
        formula=_formula,
    )
)
