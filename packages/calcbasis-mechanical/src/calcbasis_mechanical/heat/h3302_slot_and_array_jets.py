"""mechanical/H-3302 — air jets from slots and from arrays of holes on a plate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._convection import need_range
from ._jets import AIR_HEAT, JET_DISTANCE, JET_PRESSURE, JET_TEMPERATURE, JET_VELOCITY, PLATE_TEMPERATURE, Jet, survey

CALC_ID = "mechanical/H-3302"


SLOTS = survey(
    "Pages 10, 11, 16 and 18 (Gardon and Cobonpue; Gardon and Akfirat), figures 13, 16 and 17, page 22",
    "Read for the mean coefficient of one slot, of rows of slots and of square arrays of holes, and for the velocity "
    "of arrival, which is solved here from the Reynolds number that the survey gives.",
)


def _formula(v, ctx):
    kind, b, z = v["arrangement"], v["nozzle_size"] / 1000.0, v["distance"] / 1000.0
    name = "cooled_width" if kind == "single_slot" else "spacing"
    if v[name] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {kind} needs {name}.", hint="Give it, or choose another arrangement."
        )
    size, jet = v[name] / 1000.0, Jet(CALC_ID, v, ctx)
    holes = kind == "hole_array"
    need_range(CALC_ID, "distance over nozzle size", round(z / b, 9), 8.0, 40.0 if holes else 60.0)
    if kind == "single_slot":
        need_range(CALC_ID, "cooled width over slot width", round(size / b, 9), 6.0, 200.0)
    elif kind == "slot_array":
        need_range(CALC_ID, "spacing over slot width", round(size / b, 9), 16.0, 200.0)
    else:
        need_range(CALC_ID, "spacing over hole diameter", round(size / b, 9), 4.0, 40.0)
    arrival = jet.u * (6.63 * b / z if holes else 2.65 * math.sqrt(b / z))
    re = jet.reynolds(arrival, size)
    need_range(CALC_ID, "the Reynolds number of arrival", re, 1000.0, 500000.0)
    if re < 1e4 and kind == "single_slot":
        ctx.warn("slow_arrival", "The Reynolds number of arrival is below 10 000: the mean was not measured there.")
    nu = 0.286 * re**0.625 if holes else 0.36 * re**0.62
    mean = nu * jet.k / size
    share = math.pi / 4.0 * (b / size) ** 2 if holes else b / size
    flow = jet.density * jet.u * share
    flux = mean * (v["plate_temperature"] - v["jet_temperature"])
    rise = abs(flux) / (flow * AIR_HEAT)
    if rise > 0.3 * abs(v["plate_temperature"] - v["jet_temperature"]):
        ctx.warn("warm_exhaust", "The air heats up by over 30 % of the difference: less heat flows than given here.")
    return {
        "mean_coefficient": mean,
        "heat_flux": flux / 1000.0,
        "air_flux": flow * 3600.0,
        "arrival_velocity": arrival,
        "arrival_reynolds": re,
        "open_share": share,
        "air_heating": rise,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slot jet or array of slots or holes on a plate: mean coefficient and air flow",
        version="1.0.0",
        summary=(
            "Mean surface coefficient under a slot nozzle, a row of parallel slots or a square array of round "
            "holes that blow air on a plate, with the air they need."
        ),
        keywords=(
            "slot jet impingement",
            "array of impinging jets",
            "jet dryer coefficient",
            "air knife cooling",
            "nozzle field heat transfer",
            "cooling with rows of nozzles",
            "狭缝射流冲击",
            "射流阵列换热",
            "风刀冷却",
            "喷流干燥换热系数",
            "多喷嘴冲击冷却",
            "孔板射流",
        ),
        inputs=(
            Param(
                "arrangement",
                "One slot, parallel slots at even spacing, or round holes in a square pattern.",
                kind="choice",
                choices=("single_slot", "slot_array", "hole_array"),
            ),
            positive("nozzle_size", "Width of the slot, or diameter of the holes.", "mm", "B"),
            positive(
                "spacing", "Distance between the axes of the slots or holes (arrays).", "mm", "x_n", required=False
            ),
            positive(
                "cooled_width",
                "Whole width of the plate under a single slot, along the flow.",
                "mm",
                "d",
                required=False,
            ),
            JET_DISTANCE,
            JET_VELOCITY,
            JET_TEMPERATURE,
            PLATE_TEMPERATURE,
            JET_PRESSURE,
        ),
        outputs=(
            Output("mean_coefficient", "Mean coefficient over the plate.", "W/(m**2*K)", "h_m"),
            Output("heat_flux", "Mean heat flux off the plate; negative if it is heated.", "kW/m**2", "q"),
            Output("air_flux", "Mass flow of air per area of plate.", "kg/(m**2*h)", "G"),
            Output("arrival_velocity", "Velocity at which the jets arrive.", "m/s", "U_a"),
            Output("arrival_reynolds", "Reynolds number of arrival.", "1", "Re_a"),
            Output("open_share", "Area of the nozzles over the area of the plate.", "1", "φ"),
            Output("air_heating", "Rise of the air temperature by the heat it takes up.", "K", "Δt"),
        ),
        formulas=(
            "Nu = h_m·d/k = 0.36·Re_a^0.62, Re_a = U_a·d/ν (single_slot)",
            "Nu = h_m·x_n/k = 0.36·Re_a^0.62, Re_a = U_a·x_n/ν (slot_array)",
            "Nu = h_m·x_n/k = 0.286·Re_a^0.625, Re_a = U_a·x_n/ν (hole_array)",
            "U_a = 2.65·U·(B/z)^0.5 (slots), U_a = 6.63·U·B/z (holes)",
            "φ = B/d, φ = B/x_n, φ = π·B²/(4·x_n²)",
            "G = ρ·U·φ, q = h_m·(t_w − t_j), Δt = |q|/(G·c)",
        ),
        assumptions=(
            "Air blows at a right angle on a smooth flat plate and can leave freely.",
            ("Properties are taken at the mean of jet and plate temperature; the mass flow at the jet temperature."),
        ),
        limitations=(
            (
                "The survey says that the instrument behind the equation for holes may have read up to 40 % too high; "
                "it still calls the equation applicable."
            ),
            "Air that leaves across the other jets lowers the coefficient in large fields of holes.",
            (
                "Arrays: with slots closer than 16 widths, and with holes closer than 4 diameters, the jets disturb "
                "each other."
            ),
            ("If the air heats up much, the jets draw in warm air: compare the rise with the difference to the plate."),
        ),
        sources=(SLOTS,),
        related=(
            "mechanical/H-3301",
            "mechanical/H-3001",
            "mechanical/D-4104",
        ),
        formula=_formula,
    )
)
