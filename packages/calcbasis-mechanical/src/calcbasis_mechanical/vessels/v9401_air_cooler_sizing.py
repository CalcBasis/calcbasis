"""mechanical/V-9401 — preliminary sizing of an air-cooled heat exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p801_bare_pipe_heat_loss import AIR_PRESSURE, air_properties
from .v9002_lmtd import HOT_IN, HOT_OUT, log_mean
from .v9102_tube_side_coefficient import TUBE_OD

CALC_ID = "mechanical/V-9401"

METHOD = Source(
    title="Heat balance and rate equation for an air-cooled exchanger; procedure after GPSA Engineering Data "
    "Book, section 10, and Brown, R., A procedure for preliminary estimates, Chemical Engineering, 27 March 1978",
    license_status="method_cited",
    note="The air outlet temperature is not free: the bundle that gives the surface also sets the face area and "
    "with the face velocity the air flow. Here the bare-tube surface per unit face area is N_r·π·d_o/P_t, the "
    "face area is the air flow over ρ·V_f, and the air outlet temperature is solved so that the surface "
    "required by Q = U·A·F·ΔT_lm equals the surface the bundle has. This replaces the trial and error and the "
    "first-guess formula for the air temperature rise of the GPSA procedure; the typical coefficients of those "
    "references are not reproduced. Neither reference was read.",
)


def _formula(v, ctx):
    t_in, t_out, air_in = v["hot_inlet_temperature"], v["hot_outlet_temperature"], v["air_inlet_temperature"]
    if t_out > t_in:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the process stream must leave no warmer than it enters.",
            hint="hot_inlet_temperature is the process inlet, hot_outlet_temperature the process outlet.",
        )
    if t_out <= air_in:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the process outlet ({t_out:g} °C) is not above the air "
            f"inlet ({air_in:g} °C).",
            hint="Air cannot cool the process below the air inlet temperature; allow an approach of 10 K or more.",
        )
    d, pitch = v["tube_outside_diameter"] / 1e3, v["transverse_pitch"] / 1e3
    if pitch <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the transverse pitch ({pitch * 1e3:g} mm) must be larger than the tube diameter "
            f"({d * 1e3:g} mm).",
            hint="For finned tubes the pitch is larger than the fin diameter.",
        )
    duty = v["heat_duty"] * 1e3
    rows, velocity, length = v["tube_rows"], v["face_velocity"], v["tube_length"]
    u, f = v["overall_coefficient"], v["correction_factor"]
    pressure = v["air_pressure"] * 1e3
    rho = air_properties(air_in + 273.15, pressure)["rho"]
    surface_per_face = rows * math.pi * d / pitch

    def state(air_out: float) -> tuple[float, float, float, float]:
        cp = air_properties(0.5 * (air_in + air_out) + 273.15, pressure)["cp"]
        flow = duty / (cp * (air_out - air_in))
        face = flow / (rho * velocity)
        lmtd = log_mean(t_in - air_out, t_out - air_in)
        return flow, face, lmtd, duty / (u * f * lmtd) - surface_per_face * face

    low, high = air_in, t_in
    for _ in range(100):
        mid = 0.5 * (low + high)
        if state(mid)[3] > 0.0:
            high = mid
        else:
            low = mid
    air_out = 0.5 * (low + high)
    flow, face, lmtd, _gap = state(air_out)
    area = surface_per_face * face
    if air_out > t_out:
        ctx.warn(
            "temperature_cross",
            f"The air leaves at {air_out:.1f} °C, above the process outlet ({t_out:g} °C): the correction factor "
            "given must allow for this, and more rows or passes arranged in counterflow are needed.",
        )
    if t_out - air_in < 10.0:
        ctx.warn(
            "close_approach",
            f"The approach to the air inlet is {t_out - air_in:.1f} K; below about 10 K air coolers become very large.",
        )
    if not 1.5 <= velocity <= 4.0:
        ctx.warn("face_velocity_unusual", f"Face velocity {velocity:g} m/s is outside the usual 1.5 to 4 m/s.")
    return {
        "air_outlet_temperature": air_out,
        "air_mass_flow": flow,
        "air_volume_flow": flow / rho,
        "face_area": face,
        "bare_tube_area": area,
        "tube_count": area / (math.pi * d * length),
        "bundle_width": face / length,
        "mean_temperature_difference": f * lmtd,
    }


def _positive(name: str, text: str, unit: str, symbol: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Air-cooled heat exchanger: preliminary sizing",
        version="1.0.0",
        summary=(
            "First estimate of an air cooler from the duty, the process temperatures, the design air "
            "temperature and an estimated overall coefficient on the bare tube surface: air outlet temperature, "
            "air flow, face area, bare tube surface, number of tubes and bundle width for a chosen number of "
            "rows and face velocity."
        ),
        keywords=(
            "air cooler sizing",
            "air-cooled heat exchanger",
            "fin fan cooler",
            "face area",
            "air flow",
            "preliminary estimate",
            "空冷器选型",
            "空冷器",
            "迎风面积",
            "风量",
            "管排数",
        ),
        inputs=(
            _positive("heat_duty", "Heat to be removed.", "kW", "Q"),
            HOT_IN,
            HOT_OUT,
            Param(
                "air_inlet_temperature",
                "Design dry-bulb temperature of the air (a summer value exceeded a few percent of the time).",
                unit="degC",
                symbol="t_1",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            _positive(
                "overall_coefficient",
                "Estimated overall heat transfer coefficient referred to the bare outside surface of the tubes "
                "(from mechanical/V-9403 and V-9008, or from experience with similar services). No default.",
                "W/(m**2*K)",
                "U",
            ),
            Param(
                "correction_factor",
                "Correction factor F on the counterflow log mean temperature difference for the cross flow "
                "arrangement (mechanical/V-9004). No default.",
                unit="1",
                symbol="F",
                hard_min=0.5,
                hard_max=1.0,
            ),
            _positive("face_velocity", "Air velocity on the face of the bundle, at inlet conditions.", "m/s", "V_f"),
            Param(
                "tube_rows",
                "Number of tube rows in the direction of the air flow (commonly 3 to 8).",
                unit="1",
                symbol="N_r",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
            TUBE_OD,
            _positive("transverse_pitch", "Tube pitch across the air flow.", "mm", "P_t"),
            _positive("tube_length", "Length of the tubes.", "m", "L"),
            AIR_PRESSURE,
        ),
        outputs=(
            Output("air_outlet_temperature", "Temperature of the air leaving the bundle.", "degC", "t_2"),
            Output("air_mass_flow", "Air flow.", "kg/s", "ṁ_a"),
            Output("air_volume_flow", "Air flow at inlet conditions.", "m**3/s", "V̇_a"),
            Output("face_area", "Face area of the bundle.", "m**2", "A_f"),
            Output("bare_tube_area", "Outside surface of the bare tubes.", "m**2", "A"),
            Output("tube_count", "Number of tubes (not rounded).", "1", "N_t"),
            Output("bundle_width", "Total width of the bundles.", "m", "W"),
            Output(
                "mean_temperature_difference",
                "Corrected mean temperature difference F·ΔT_lm.",
                "delta_degC",
                "ΔT_m",
                intermediate=True,
            ),
        ),
        formulas=(
            "Q = ṁ_a·c_p·(t_2 − t_1) = U·A·F·ΔT_lm",
            "ΔT_lm = [(T_1 − t_2) − (T_2 − t_1)]/ln[(T_1 − t_2)/(T_2 − t_1)]",
            "A_f = ṁ_a/(ρ_1·V_f), A = N_r·(π·d_o/P_t)·A_f",
            "N_t = A/(π·d_o·L), W = A_f/L",
        ),
        assumptions=(
            "Dry air with properties from the fits of mechanical/P-801; density at the air inlet.",
            "The face area is tube length times bundle width; every row has the same number of tubes at the "
            "transverse pitch.",
            "Constant overall coefficient and a single-phase or constant-temperature process side, so that the "
            "log mean temperature difference applies.",
        ),
        limitations=(
            "An estimate for layout, budget and a first tube count: the overall coefficient is an input, and "
            "the result is only as good as it is. A rating needs the air-side coefficient and pressure drop "
            "(mechanical/V-9403, V-9404), the tube side and the fan.",
            "No header, fan, plenum or bay arrangement; round the tube count and width to real bundles.",
        ),
        sources=(METHOD,),
        related=("mechanical/V-9403", "mechanical/V-9404", "mechanical/V-9004", "mechanical/V-9013"),
        formula=_formula,
    )
)
