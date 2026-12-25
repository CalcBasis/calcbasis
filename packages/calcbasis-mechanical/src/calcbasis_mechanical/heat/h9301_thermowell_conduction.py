"""mechanical/H-9301 — conduction error of a thermowell or probe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_FIN, coefficient, positive, scope_error, temperature
from ._sensors import thermometry

CALC_ID = "mechanical/H-9301"


BULB = thermometry(
    "Equations 3 to 9 and 13",
    "Read for the bulb with a part in the stream and a part without heat exchange, and for the check at the far end of "
    "the sensing element. The section of the wall is taken exactly, not as a thin sheet.",
)


def _formula(v, ctx):
    outer, k = v["outer_diameter"] / 1000.0, v["conductivity"]
    inner = 0.0
    if v["wall_thickness"] is not None:
        inner = outer - 2.0 * v["wall_thickness"] / 1000.0
        if inner <= 0.0:
            raise scope_error(CALC_ID, "the wall is thicker than half the diameter.", "Leave it out for a solid stem.")
    length, still, sensor = (v[n] / 1000.0 for n in ("immersion", "still_length", "sensing_length"))
    if sensor >= length:
        raise scope_error(CALC_ID, "the sensing element is as long as the immersion.", "Check the lengths.")
    m = math.sqrt(v["coefficient"] * 4.0 * outer / (k * (outer**2 - inner**2)))

    def share(depth: float) -> float:
        x, y = m * depth, m * sensor
        # divided by cosh x, so that long stems do not overflow
        return (
            math.exp(y - x) * (1.0 + math.exp(-2.0 * y)) / (1.0 + math.exp(-2.0 * x)) / (1.0 + m * still * math.tanh(x))
        )

    psi, root = share(length), v["root_temperature"]
    if v["reading"] == "fluid":
        fluid = v["temperature"]
        shown = fluid + psi * (root - fluid)
    else:
        shown = v["temperature"]
        if psi > 0.9:
            raise scope_error(
                CALC_ID,
                "the sensor shows little more than the temperature of the root.",
                "Immerse it deeper: the fluid cannot be told from this reading.",
            )
        fluid = (shown - psi * root) / (1.0 - psi)
        if fluid < -273.15:
            raise scope_error(CALC_ID, "the fluid would be below absolute zero.", "Check the temperatures.")
    out = {
        "error": shown - fluid,
        "fluid_temperature": fluid,
        "indicated_temperature": shown,
        "error_ratio": psi,
        "fin_number": m * length,
    }
    if v["allowed_error"] is not None:
        gap = abs(root - fluid)
        if gap * share(sensor) <= v["allowed_error"]:
            out["needed_immersion"] = sensor * 1000.0
        else:
            low, high = sensor, sensor + 1.0 / m
            while gap * share(high) > v["allowed_error"]:
                high += 1.0 / m
            for _ in range(100):
                middle = (low + high) / 2.0
                low, high = (middle, high) if gap * share(middle) > v["allowed_error"] else (low, middle)
            out["needed_immersion"] = high * 1000.0
        if abs(out["error"]) > v["allowed_error"]:
            ctx.warn(
                "error_too_large", "The error is larger than allowed: immerse the stem deeper or insulate its root."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermowell or probe: error by conduction along the stem",
        version="1.0.0",
        summary=(
            "Error of a thermometer in a well or of a sheathed probe because heat runs along its stem to the "
            "warmer or colder pipe wall, the true temperature of the fluid, and the immersion that keeps the "
            "error small."
        ),
        keywords=(
            "thermowell conduction error",
            "stem conduction error",
            "thermowell immersion length",
            "probe immersion depth",
            "thermometer pocket error",
            "sheathed thermocouple error",
            "热电偶套管误差",
            "测温套管导热误差",
            "插入深度",
            "温度计套管",
            "导热误差",
            "热电阻插入长度",
        ),
        inputs=(
            Param(
                "reading",
                "What the given temperature is: that shown by the sensor, or the true one of the fluid.",
                kind="choice",
                choices=("indicated", "fluid"),
            ),
            temperature("temperature", "Temperature shown by the sensor, or true temperature of the fluid.", "t_x"),
            temperature("root_temperature", "Temperature of the stem where it is held.", "t_r"),
            positive("immersion", "Length of the stem in the stream.", "mm", "L"),
            Param(
                "still_length",
                "Length of the stem between the stream and the place where it is held, without heat exchange.",
                unit="mm",
                symbol="L_s",
                hard_min=0.0,
                default=0.0,
                default_reason="held where the stream begins",
            ),
            Param(
                "sensing_length",
                "Length of the sensing element from the tip; its far end is checked.",
                unit="mm",
                symbol="L_1",
                hard_min=0.0,
                default=0.0,
                default_reason="sensing point at the tip",
            ),
            positive("outer_diameter", "Outer diameter of the stem.", "mm", "D"),
            positive(
                "wall_thickness",
                "Thickness of the wall of the well; left out for a solid stem.",
                "mm",
                "b",
                required=False,
            ),
            positive("conductivity", "Conductivity of the stem.", "W/(m*K)", "k"),
            coefficient("coefficient", "Surface coefficient of the stream on the stem, from mechanical/H-3003.", "h"),
            positive("allowed_error", "Error to keep, for the immersion it needs.", "K", "Δ_a", required=False),
        ),
        outputs=(
            Output("error", "Temperature shown less that of the fluid.", "K", "Δt"),
            Output("fluid_temperature", "Temperature of the fluid.", "degC", "t_f"),
            Output("indicated_temperature", "Temperature shown by the sensor.", "degC", "t_i"),
            Output("error_ratio", "Error over the difference between root and fluid.", "1", "ψ"),
            Output("fin_number", "Fin number of the immersed stem.", "1", "m_L"),
            Output("needed_immersion", "Immersion that keeps the error.", "mm", "L_n"),
        ),
        formulas=(
            "m = [h·π·D/(k·A)]^0.5, m_L = m·L",
            "A = π·(D² − d²)/4, d = D − 2·b (well), A = π·D²/4 (solid)",
            "ψ = cosh(m·L_1)/[cosh(m·L) + m·L_s·sinh(m·L)]",
            "Δt = ψ·(t_r − t_f), t_i = t_f + Δt",
            "t_f = (t_i − ψ·t_r)/(1 − ψ)",
            "ψ·|t_r − t_f| = Δ_a at L = L_n",
        ),
        assumptions=(
            "The stem is a fin with an insulated tip, at one temperature over its section.",
            (
                "The sensor takes the temperature of the stem around it; heat through the leads and the filling is "
                "left out."
            ),
        ),
        limitations=(
            "The coefficient over the tip and the turbulence of the stream change the error of short stems.",
            "Radiation to a colder or hotter wall adds an error of its own: see mechanical/H-9302.",
            "Strength and vibration of the well are not checked here.",
        ),
        sources=(
            BULB,
            AHTT_FIN,
        ),
        related=(
            "mechanical/H-1301",
            "mechanical/H-3003",
            "mechanical/H-9302",
            "mechanical/H-9304",
        ),
        formula=_formula,
    )
)
