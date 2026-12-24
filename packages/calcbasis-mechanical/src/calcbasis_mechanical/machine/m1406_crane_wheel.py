"""mechanical/M-1406 — tread diameter of a crane wheel on its rail (IS 3177)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1406"
IS_3177 = Source(
    title="IS 3177:2020, Electric overhead travelling crane and gantry crane for all applications: Code of practice (third "
    "revision)",
    publisher="Bureau of Indian Standards, 2020",
    license_status="cite_only",
    section="12.2 to 12.5, 12.8, tables 6 to 8",
    url="https://archive.org/details/gov.in.is.3177.2020",
    note="Read for the wheel diameter with the mean load, the check of the largest load, the useful rail width, the standard diameters "
    "and the friction of driven wheels. Tables 6 and 7 with P_L and c_1 are not reproduced; their values are inputs.",
)
HERTZ = Source(
    title="Hertz line contact of a cylinder on a flat rail",
    license_status="own_derivation",
    note="p_0 = √(P·E/(2·π·(1 − ν²)·R·a)) for a wheel and a rail of steel, E = 206000 MPa and ν = 0.3. For information; the standard "
    "limits the diameter, not this pressure.",
)
CLASSES = {"M1": 1.25, "M2": 1.25, "M3": 1.12, "M4": 1.12, "M5": 1.00, "M6": 0.90, "M7": 0.80, "M8": 0.80}
SIZES = (160.0, 200.0, 250.0, 320.0, 400.0, 500.0, 630.0, 710.0, 800.0, 900.0, 1000.0, 1120.0, 1250.0)
FRICTION = {"dry": 0.20, "damp": 0.15}


def _formula(v, ctx):
    high, low = v["largest_load"], v["smallest_load"]
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest wheel load of {low:g} kN is above the largest of {high:g} kN.",
            hint="Swap largest_load and smallest_load.",
        )
    width = v["rail_width"] - v["corner_radius"] * (2.0 if v["rail_head"] == "flat" else 4.0 / 3.0)
    if width <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corners of {v['corner_radius']:g} mm leave no useful width of the rail.",
            hint="Check rail_width and corner_radius.",
        )
    mean = (2.0 * high + low) / 3.0
    duty, limit = CLASSES[v["mechanism_class"]], v["limiting_pressure"]
    # running (mean load, speed and duty) and strength (largest load)
    need = max(mean * 1e3 / (limit * width * v["speed_factor"] * duty), high * 1e3 / (1.9 * limit * width))
    out = {
        "required_diameter": need,
        "mean_load": mean,
        "useful_width": width,
        "duty_factor": duty,
    }
    size = next((s for s in SIZES if s >= need * (1.0 - 1e-9)), None)
    if size is not None:
        out["standard_diameter"] = size
    else:
        ctx.warn(
            "too_large", "The wheel would need more than 1250 mm. Use more wheels, a harder wheel or a wider rail."
        )
    chosen = v["wheel_diameter"] or size
    if v["wheel_diameter"] is not None:
        out["reserve"] = chosen / need
        if chosen < need * (1.0 - 1e-9):
            ctx.warn("wheel_too_small", f"The wheel is smaller than the required diameter of {need:.4g} mm.")
    if chosen is not None:
        out["largest_allowed_load"] = 1.9 * limit * chosen * width / 1e3
        out["contact_pressure"] = math.sqrt(high * 1e3 * 206000.0 / (math.pi * 2.0 * 0.91 * (chosen / 2.0) * width))
        if v["travel_speed"] is not None:
            out["wheel_speed"] = v["travel_speed"] * 1e3 / (math.pi * chosen)
    out["traction_limit"] = FRICTION[v["rail_state"]] * low
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane wheel diameter on a rail",
        version="2.0.0",
        summary="Least tread diameter of a crane or trolley wheel for its loads, rail and duty by IS 3177, the next standard size, the contact "
        "pressure and the grip of a driven wheel.",
        keywords=(
            "crane wheel diameter",
            "track wheel",
            "wheel load on rail",
            "trolley wheel",
            "end truck wheel selection",
            "rail width wheel",
            "wheel slip crane drive",
            "车轮直径",
            "起重机车轮",
            "车轮踏面 轨道",
            "轮压",
            "行车轮选型",
        ),
        inputs=(
            positive("largest_load", "Largest static load of the wheel.", "kN", "P_max"),
            positive("smallest_load", "Smallest static load of the wheel.", "kN", "P_min"),
            positive("rail_width", "Width of the rail head.", "mm", "B"),
            Param(
                "corner_radius",
                "Radius of the rounded corners of the rail head.",
                unit="mm",
                symbol="r",
                default=0.0,
                default_reason="square corners",
                hard_min=0.0,
            ),
            Param(
                "rail_head",
                "Shape of the running surface of the rail.",
                kind="choice",
                choices=("flat", "convex"),
                default="flat",
                default_reason="flat bar or flat rail head",
            ),
            Param("mechanism_class", "Class of the travel drive.", kind="choice", choices=tuple(CLASSES)),
            Param(
                "limiting_pressure",
                "Limiting pressure for the tensile strength of the wheel, table 6 of the standard: 5.0 to 8.5 MPa. The table also asks for "
                "a least strength of the rail.",
                unit="MPa",
                symbol="P_L",
                hard_min=5.0,
                hard_max=8.5,
            ),
            Param(
                "speed_factor",
                "Factor for the speed of the wheel, table 7; 1 at 31.5 turns a minute, less when it turns faster.",
                symbol="c_1",
                hard_min=0.66,
                hard_max=1.17,
            ),
            optional("wheel_diameter", "Tread diameter of the chosen wheel.", "mm", "D_w"),
            optional("travel_speed", "Travel speed, to find the speed of the wheel.", "m/min", "v"),
            Param(
                "rail_state",
                "State of the rail for the grip of a driven wheel.",
                kind="choice",
                choices=tuple(FRICTION),
                default="damp",
                default_reason="smaller friction",
            ),
        ),
        outputs=(
            Output("required_diameter", "Least tread diameter.", "mm", "D"),
            Output("standard_diameter", "Next standard diameter.", "mm", "D_N"),
            Output("reserve", "Chosen diameter over the least one.", "1", "D_w/D"),
            Output(
                "contact_pressure",
                "Hertz pressure on a flat rail under the largest load, for information.",
                "MPa",
                "p_0",
            ),
            Output("wheel_speed", "Speed of the wheel. Check the speed factor with it.", "rpm", "n"),
            Output(
                "traction_limit", "Drive force that the least loaded wheel can pass on without slipping.", "kN", "F_t"
            ),
            Output("largest_allowed_load", "Largest static load that the chosen wheel may carry.", "kN", "P_all"),
            Output("mean_load", "Mean wheel load.", "kN", "P_mean", intermediate=True),
            Output("useful_width", "Useful width of the rail.", "mm", "w", intermediate=True),
            Output("duty_factor", "Factor for the class of the drive.", "1", "c_2", intermediate=True),
        ),
        formulas=(
            "P_mean = (2·P_max + P_min)/3",
            "w = B − 2·r for a flat head, w = B − 4·r/3 for a convex head",
            "D = max(P_mean/(P_L·w·c_1·c_2); P_max/(1.9·P_L·w)), P in N, w and D in mm",
            "c_2 = 1.25 for M1 and M2, 1.12 for M3 and M4, 1 for M5, 0.9 for M6, 0.8 for M7 and M8",
            "P_all = 1.9·P_L·D_w·w",
            "p_0 = √(P_max·E/(2·π·(1 − ν²)·(D_w/2)·w)), n = v/(π·D_w)",
            "F_t = μ·P_min, μ = 0.2 on dry and 0.15 on damp rails",
        ),
        assumptions=(
            "The rail is straight and well aligned, and the wheel runs without skew.",
            "Without wheel_diameter the pressure and the speed are for the next standard diameter.",
        ),
        limitations=(
            "The formula has the form of IS 3177 and goes only with the factors of that standard. ISO 16881-1 uses others.",
            "Loads are static, without the dynamic factor (12.4).",
            "A surface-hardened wheel counts only with the strength of its steel before the treatment (12.2).",
        ),
        sources=(IS_3177, HERTZ),
        related=("mechanical/M-7308", "mechanical/M-1402", "mechanical/M-6401"),
        formula=_formula,
    )
)
