"""mechanical/Y-1302 — temperature at the cutting edge (Cook)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT, MSU

CALC_ID = "mechanical/Y-1302"


def _formula(v, ctx):
    heat = v["density"] * v["specific_heat"]  # J/(m³·K)
    a = v["conductivity"] / heat * 1.0e6
    adiabatic = v["specific_energy"] * 1.0e9 / heat
    number = v["cutting_speed"] * 1000.0 / 60.0 * v["chip_thickness"] / a
    rise = 0.4 * adiabatic * number**0.333
    if v["start_temperature"] + rise > 1500.0:
        ctx.warn(
            "very_hot",
            "The estimate lies above 1500 °C, near or beyond the melting point of steel; the real energy falls as the "
            "chip softens.",
        )
    return {
        "interface_temperature": v["start_temperature"] + rise,
        "interface_rise": rise,
        "adiabatic_rise": adiabatic,
        "diffusivity": a,
        "thermal_number": number,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature at the cutting edge (Cook)",
        version="1.0.0",
        summary="Mean temperature between chip and tool from the specific cutting energy, cutting speed, chip thickness and the thermal properties of the work material, with the rise of the chip without heat loss.",
        keywords=(
            "cutting temperature",
            "tool chip interface temperature",
            "Cook equation",
            "heat in machining",
            "切削温度",
            "刀屑界面温度",
            "切削热",
            "Cook公式",
        ),
        inputs=(
            Param(
                "specific_energy",
                "Specific cutting energy; the same number as the specific cutting force (1 J/mm³ = 1000 MPa).",
                unit="J/mm**3",
                symbol="u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "chip_thickness", "Uncut chip thickness.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "density",
                "Density of the work material.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_heat",
                "Specific heat of the work material.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductivity",
                "Thermal conductivity of the work material.",
                unit="W/(m*K)",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature of the work before the cut.",
                unit="degC",
                symbol="t_0",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("interface_temperature", "Mean temperature between chip and tool.", "degC", "t_i"),
            Output("interface_rise", "Rise of that temperature.", "delta_degC", "Δt_i"),
            Output("adiabatic_rise", "Rise of the chip if all energy stayed in it.", "delta_degC", "Δt_a"),
            Output("diffusivity", "Thermal diffusivity of the work material.", "mm**2/s", "a"),
            Output("thermal_number", "Speed times thickness over the diffusivity.", "1", "Pe"),
        ),
        formulas=(
            "Δt_a = u/(ρ·c)",
            "a = λ/(ρ·c), Pe = v_c·h/a",
            "Δt_i = 0.4·Δt_a·Pe^0.333",
            "t_i = t_0 + Δt_i",
        ),
        assumptions=(
            "The cut is dry.",
            "The properties of the work material are constant; take them at a mean temperature if known.",
        ),
        limitations=(
            "An estimate from a dimensional analysis fitted to tests; it can miss a measured temperature by some 100 °C.",
            "The tool material is not included: a tool that conducts heat well runs cooler.",
        ),
        sources=(
            MSU,
            MIT,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-1205",
            "mechanical/Y-1304",
        ),
        formula=_formula,
    )
)
