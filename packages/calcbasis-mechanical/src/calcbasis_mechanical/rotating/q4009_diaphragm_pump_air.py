"""mechanical/Q-4009 — flow and air consumption of an air operated diaphragm pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CONTINUITY, IDEAL_GAS, scope_error

CALC_ID = "mechanical/Q-4009"


def _formula(v, ctx):
    reserve = v["air_pressure"] - v["liquid_pressure"]
    if reserve <= 0.0:
        raise scope_error(
            CALC_ID,
            "the liquid needs at least the pressure of the air, so the pump stalls.",
            "Raise the air pressure or use a pump with pressure ratio.",
        )
    if reserve < 0.1 * v["air_pressure"]:
        ctx.warn("near_stall", "Little pressure is left for friction: the pump gets slow or stalls.")
    swept = v["flow"] / v["volumetric_efficiency"]  # L/min
    ratio = (v["air_pressure"] + v["atmospheric_pressure"]) / v["atmospheric_pressure"]
    air = swept * (1.0 + v["dead_share"]) * ratio
    useful = v["flow"] / 60000.0 * v["liquid_pressure"]
    out = {
        "strokes": swept / v["stroke_volume"],
        "air_consumption": air,
        "air_ratio": air / v["flow"],
        "useful_power": useful,
        "pressure_reserve": reserve,
    }
    if v["specific_energy"] is not None:
        out["electric_power"] = air * 0.06 * v["specific_energy"]
        out["total_efficiency"] = useful / out["electric_power"]
        if out["total_efficiency"] > 1.0:
            raise scope_error(
                CALC_ID, "the efficiency would exceed one.", "Check the energy per free air, about 0.1 kWh/m³."
            )
        if v["hours"] is not None and v["energy_price"] is not None:
            out["yearly_cost"] = out["electric_power"] * v["hours"] * v["energy_price"]
    if v["energy_price"] is not None and "yearly_cost" not in out:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the cost needs specific_energy and hours.", hint="Give both with the price."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow and air consumption of an air operated diaphragm pump",
        version="1.0.0",
        summary="Stroke rate, air consumption, air power and running cost of an air operated double diaphragm pump from its flow, the volume per stroke, the air pressure and the pressure that it works against.",
        keywords=(
            "air operated double diaphragm pump",
            "AODD",
            "diaphragm pump air consumption",
            "strokes per minute",
            "气动隔膜泵",
            "双隔膜泵",
            "耗气量",
            "冲程次数",
        ),
        inputs=(
            Param("flow", "Flow of the liquid.", unit="L/min", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stroke_volume",
                "Liquid that one diaphragm moves in one stroke.",
                unit="L",
                symbol="V_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volumetric_efficiency",
                "Flow over the volume that the diaphragms sweep.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="tight valves",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "air_pressure",
                "Gauge pressure of the air in the pump.",
                unit="kPa",
                symbol="p_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_share",
                "Air space that is filled in vain, over the volume of the stroke.",
                symbol="s_d",
                required=False,
                default=0.0,
                default_reason="no dead space",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "liquid_pressure",
                "Pressure difference between outlet and inlet of the pump.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Atmospheric pressure.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_energy",
                "Electric energy that the compressor needs per free air.",
                unit="kW*hour/m**3",
                symbol="e_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_max=8784.0,
            ),
            Param(
                "energy_price",
                "Price of the energy, in any currency per kWh.",
                unit="1/(kW*hour)",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("strokes", "Strokes of both diaphragms together per minute.", "1/min", "n"),
            Output("air_consumption", "Air at atmospheric pressure and the temperature of the net.", "L/min", "q_a"),
            Output("air_ratio", "Free air per volume of liquid.", "1", "r_a"),
            Output("useful_power", "Power given to the liquid.", "kW", "P_h"),
            Output(
                "pressure_reserve",
                "Air pressure less the pressure of the liquid, for friction and the diaphragms.",
                "kPa",
                "Δp_r",
            ),
            Output("electric_power", "Electric power of the compressor for this air.", "kW", "P_e"),
            Output("total_efficiency", "Power in the liquid over the electric power.", "1", "η"),
            Output("yearly_cost", "Cost per year, in the currency of the price.", "1", "C"),
        ),
        formulas=(
            "n = Q/(η_v·V_s)",
            "q_a = n·V_s·(1 + s_d)·(p_g + p_a)/p_a",
            "P_h = Q·Δp, P_e = q_a·e_c, η = P_h/P_e, C = P_e·t·c",
        ),
        assumptions=(
            "Each stroke fills the air chamber to the full air pressure.",
            "Air chamber and liquid chamber sweep the same volume (pressure ratio 1:1).",
            "The air has the temperature of the net.",
        ),
        limitations=(
            "Fast pumps do not fill their chambers and need less air than computed; the curve of the maker counts.",
            "Ice in the exhaust can slow the pump down.",
        ),
        sources=(
            CONTINUITY,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/F-9103",
            "mechanical/F-9307",
            "mechanical/Q-4001",
        ),
        formula=_formula,
    )
)
