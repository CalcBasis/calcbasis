"""mechanical/Q-1101 — power chain from the fluid to the mains."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, G, one_of

CALC_ID = "mechanical/Q-1101"


def _formula(v, ctx):
    q = v["flow"] / 3600.0
    given = one_of(CALC_ID, v, ("pressure_rise", "head", "fluid_power"))
    if given == "head":
        if v["density"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a head needs the density.", hint="Water has about 1000 kg/m³."
            )
        useful = v["density"] * G * q * v["head"] / 1000.0
    elif given == "pressure_rise":
        useful = q * v["pressure_rise"]
    else:
        useful = v["fluid_power"]
    shaft = useful / v["machine_efficiency"]
    output = shaft / v["drive_efficiency"]
    electrical = output / (v["motor_efficiency"] * v["converter_efficiency"])
    out = {
        "electrical_input": electrical,
        "shaft_power": shaft,
        "motor_output": output,
        "useful_power": useful,
        "overall_efficiency": useful / electrical,
        "energy_per_volume": electrical / v["flow"],
    }
    if v["motor_rating"] is not None:
        out["motor_load"] = output / v["motor_rating"]
        if out["motor_load"] > 1.0 + 1e-9:
            ctx.warn("motor_overloaded", f"The motor would run at {100.0 * out['motor_load']:.4g} % of its rating.")
    if v["hours"] is not None:
        out["annual_energy"] = electrical * v["hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power chain from the fluid to the mains",
        version="1.0.0",
        summary="Shaft power, motor output and electrical input of a pump, fan or compressor from the power given to the fluid and the efficiencies of machine, drive, motor and converter, with the energy per cubic metre and per year.",
        keywords=(
            "shaft power",
            "motor input power",
            "overall efficiency",
            "specific energy",
            "drive train efficiency",
            "轴功率",
            "输入电功率",
            "机组总效率",
            "单位电耗",
            "传动效率",
        ),
        inputs=(
            Param("flow", "Volume flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pressure_rise",
                "Pressure rise of a liquid or of a gas at low pressure. Give this, the head or the fluid power.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Head. It needs the density.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the fluid, with the head.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid_power",
                "Power given to the fluid, for example the ideal power of a compressor.",
                unit="kW",
                symbol="P_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machine_efficiency",
                "Efficiency of pump, fan or compressor, on the same basis as the fluid power.",
                symbol="η_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of belt, gear and coupling together.",
                symbol="η_d",
                required=False,
                default=1.0,
                default_reason="direct drive",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor.",
                symbol="η_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "converter_efficiency",
                "Efficiency of the frequency converter.",
                symbol="η_c",
                required=False,
                default=1.0,
                default_reason="no converter",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_rating",
                "Rated output of the chosen motor.",
                unit="kW",
                symbol="P_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("electrical_input", "Power taken from the mains.", "kW", "P_1"),
            Output("shaft_power", "Power at the shaft of the machine.", "kW", "P_s"),
            Output("motor_output", "Power that the motor must give.", "kW", "P_2"),
            Output("useful_power", "Power given to the fluid.", "kW", "P_u"),
            Output("overall_efficiency", "Fluid power over power from the mains.", "1", "η_o"),
            Output("energy_per_volume", "Electricity per cubic metre at the flow given.", "kW*hour/m**3", "e_V"),
            Output("motor_load", "Motor output over its rating.", "1", "r_m"),
            Output("annual_energy", "Electricity per year.", "kW*hour", "E_a"),
        ),
        formulas=(
            "P_u = Q·Δp or ρ·g·Q·H or P_h",
            "P_s = P_u/η_p, P_2 = P_s/η_d",
            "P_1 = P_2/(η_m·η_c), η_o = P_u/P_1",
            "e_V = P_1/Q, E_a = P_1·t_a, r_m = P_2/P_N",
        ),
        assumptions=(
            "The efficiencies hold at the duty point.",
            "With a pressure rise the density is the same before and after the machine.",
        ),
        limitations=(
            "For a gas with a pressure ratio above about 1.03 use the power of compression as the fluid power, from mechanical/Q-7001 or mechanical/Q-8002.",
            "Motors lose efficiency below about half load.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/P-338",
            "mechanical/Q-1102",
            "mechanical/Q-7001",
            "mechanical/Q-6001",
        ),
        formula=_formula,
    )
)
