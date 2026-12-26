"""mechanical/Z-6101 — power and torque of a horizontal or inclined screw conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SCREW_MATERIALS, SCREW_STUDY, G

CALC_ID = "mechanical/Z-6101"


FLIGHTS = {"full": 1.0, "combined": 0.9, "ribbon": 0.8, "paddles": 0.5}


def _formula(v, ctx):
    factor = v["material_factor"]
    if v["material"] != "own":
        if factor is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: give material or material_factor, not both.", hint="Drop one."
            )
        factor = SCREW_MATERIALS[v["material"]]
    elif factor is None:
        raise CalcError("missing_input", f"{CALC_ID}: choose a material or give material_factor.", hint="Give one.")
    keep, turn = 1.0 - 0.02 * v["incline"], FLIGHTS[v["flight"]]
    size = [v[n] for n in ("screw_diameter", "pitch", "filling")]
    if v["flow"] is not None:
        if any(x is not None for x in size):
            raise CalcError("invalid_value", f"{CALC_ID}: give the flow or the size, not both.", hint="Drop one.")
        volume = 1000.0 * v["flow"] / v["bulk_density"]
    elif any(x is None for x in size):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: without a flow, screw_diameter, pitch and filling are needed.",
            hint="Give them.",
        )
    else:
        bore, pitch = v["screw_diameter"] / 1000.0, v["pitch"] / 1000.0
        volume = 15.0 * math.pi * bore**2 * pitch * v["speed"] * v["filling"] * keep * turn
    flow = volume * v["bulk_density"] / 1000.0
    lift = v["length"] * math.sin(math.radians(v["incline"]))
    shaft = flow * G * (factor * v["length"] + lift) / (3600.0 * turn)
    return {
        "motor_power": shaft / v["efficiency"],
        "shaft_power": shaft,
        "shaft_torque": 30000.0 * shaft / (math.pi * v["speed"]),
        "mass_flow": flow,
        "volume_flow": volume,
        "incline_factor": keep,
        "lift": lift,
        "used_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Power and torque of a horizontal or inclined screw conveyor",
        version="1.0.0",
        summary="Motor power and shaft torque of a screw conveyor from material factor, length and lift, for a given flow or for diameter, pitch, speed and filling with the loss of capacity on an incline.",
        keywords=(
            "screw conveyor power",
            "auger torque",
            "material factor",
            "inclined screw conveyor",
            "flight type",
            "螺旋输送机功率",
            "螺旋扭矩",
            "物料阻力系数",
            "倾斜螺旋",
            "绞龙电机",
        ),
        inputs=(
            Param(
                "length",
                "Length of the conveyor along its axis.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "material",
                "Material, for the factor of the study.",
                kind="choice",
                choices=(
                    "own",
                    "almonds",
                    "asbestos_ore",
                    "barley",
                    "buckwheat",
                    "cement",
                    "anthracite",
                    "lignite",
                    "coffee_beans",
                    "ground_coffee",
                    "corn_meal",
                    "corn_seed",
                    "cotton_seed",
                    "fertilizer",
                    "flaxseed",
                    "gravel",
                    "hops",
                    "iron_ore",
                    "malt",
                    "oat_flakes",
                    "potassium_salt",
                    "rye_flakes",
                    "rye",
                    "salt",
                    "sand",
                    "semolina",
                    "sodium_acetate",
                    "soil",
                    "soybean_flakes",
                    "soybeans",
                    "starch",
                    "refined_sugar",
                    "powdered_sugar",
                    "sulfur",
                    "sunflower_seed",
                    "tobacco",
                    "wheat_flakes",
                    "wheat",
                ),
                required=False,
                default="own",
                default_reason="factor given directly",
            ),
            Param(
                "material_factor",
                "Factor for the resistance of the material, if it is not in the list.",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "incline",
                "Slope of the axis.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=0.0,
                hard_max=25.0,
            ),
            Param(
                "flow",
                "Mass flow. Give this or diameter, pitch and filling.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_diameter",
                "Outer diameter of the screw.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Pitch of the flights.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "filling",
                "Share of the full circle that is filled.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("speed", "Speed of the screw.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flight",
                "Type of flight.",
                kind="choice",
                choices=("full", "combined", "ribbon", "paddles"),
                required=False,
                default="full",
                default_reason="usual screw",
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="power at the screw shaft",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("motor_power", "Power of the motor.", "kW", "P_M"),
            Output("shaft_power", "Power at the screw shaft.", "kW", "P_S"),
            Output("shaft_torque", "Torque at the screw shaft.", "N*m", "M"),
            Output("mass_flow", "Mass flow.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow.", "m**3/h", "Q_V"),
            Output("incline_factor", "Share of the level capacity that is left on the incline.", "1", "k"),
            Output("lift", "Height gained.", "m", "H"),
            Output("used_factor", "Material factor used.", "1", "f", intermediate=True),
        ),
        formulas=(
            "Q_V = 15·π·D²·s·n·φ·k·c_z",
            "P_M = Q_V·ρ·g·(f_m·L + H)/(3600·c_z·η), H = L·sin α",
            "k = 1 − 0.02·α, M = 9549·P_S/n",
        ),
        assumptions=(
            "The section of the shaft is neglected, as in the study.",
            "The incline factor is interpolated between the values of the study: 1.0 level, 0.9 at 5 deg down to 0.5 at 25 deg.",
        ),
        limitations=(
            "Steeper screws and vertical screws work in another way and are not covered.",
            "The factors hold for normal running. Starting a full trough, sticky material and jammed lumps need much more torque.",
            "The study gives 0.6 to 0.75 for cut and folded flights; they are not in the list.",
        ),
        sources=(SCREW_STUDY,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-6105",
            "mechanical/M-2006",
        ),
        formula=_formula,
    )
)
