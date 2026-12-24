"""mechanical/H-1101 — plate with a uniform heat source."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_SOURCE_SLAB, FOURIER, coefficient, positive, scope_error, temperature

CALC_ID = "mechanical/H-1101"


def _formula(v, ctx):
    k, source = v["conductivity"], v["heat_source"]
    whole = v["thickness"] / 1000.0
    way = whole / 2.0 if v["cooled_sides"] == "both" else whole
    film = 1.0 / v["coefficient"] if v["coefficient"] is not None else 0.0
    flux = source * way
    surface = v["fluid_temperature"] + flux * film
    rise = source * way**2 / (2.0 * k)
    out = {
        "surface_temperature": surface,
        "highest_temperature": surface + rise,
        "heat_flux": flux,
        "inner_rise": rise,
        "film_rise": flux * film,
    }
    if v["depth"] is not None:
        x = v["depth"] / 1000.0
        if x > whole:
            raise scope_error(CALC_ID, "the depth is greater than the thickness.", "Count it from the cooled surface.")
        out["depth_temperature"] = surface + source * x * (way - x / 2.0) / k
    if v["temperature_limit"] is not None:
        room = v["temperature_limit"] - v["fluid_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the limit is not above the coolant.", "Raise the limit or cool more deeply.")
        out["largest_heat_source"] = room / (way * film + way**2 / (2.0 * k))
        if out["highest_temperature"] > v["temperature_limit"]:
            ctx.warn("too_hot", "The hottest place exceeds the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plate with a uniform heat source: highest temperature",
        version="1.0.0",
        summary=(
            "Highest temperature and temperature at any depth of a plate that releases heat evenly, cooled alike "
            "on both sides or on one side with the other insulated: setting concrete, resistance heaters, fuel "
            "plates, curing resin."
        ),
        keywords=(
            "heat generation in a slab",
            "plane wall internal heat generation",
            "maximum temperature heated plate",
            "exothermic slab",
            "内热源平壁",
            "平板发热最高温度",
            "均匀内热源",
            "发热板温度分布",
        ),
        inputs=(
            Param(
                "cooled_sides",
                "Both faces cooled alike, or one with the other insulated.",
                kind="choice",
                choices=("both", "one"),
            ),
            positive("thickness", "Whole thickness of the plate.", "mm", "L"),
            positive("heat_source", "Heat released per volume.", "W/m**3", "q_v"),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            temperature(
                "fluid_temperature",
                "Temperature of the coolant when its coefficient is given, else of the cooled surface.",
                "t_f",
            ),
            coefficient("coefficient", "Surface coefficient on the cooled surface.", "h", required=False),
            Param(
                "depth",
                "Distance from the cooled surface at which the temperature is wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            temperature(
                "temperature_limit",
                "Highest temperature allowed in the material, for the greatest heat source.",
                "t_l",
                required=False,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Temperature of the cooled surface.", "degC", "t_s"),
            Output(
                "highest_temperature", "Highest temperature: in the middle, or at the insulated face.", "degC", "t_m"
            ),
            Output("heat_flux", "Heat flux through a cooled surface.", "W/m**2", "q_A"),
            Output("inner_rise", "Rise from the surface to the hottest place.", "delta_degC", "Δt_k"),
            Output("film_rise", "Rise from the coolant to the surface.", "delta_degC", "Δt_h"),
            Output("depth_temperature", "Temperature at the depth.", "degC", "t_x"),
            Output("largest_heat_source", "Heat source that brings the hottest place to the limit.", "W/m**3", "q_l"),
        ),
        formulas=(
            "L_c = L/2 (both), L (one)",
            "q_A = q_v·L_c",
            "Δt_h = q_A/h, t_s = t_f + Δt_h",
            "Δt_k = q_v·L_c²/(2·k), t_m = t_s + Δt_k",
            "t_x = t_s + q_v·(L_c·x − x²/2)/k",
            "q_l = (t_l − t_f)/(L_c/h + L_c²/(2·k))",
        ),
        assumptions=("Steady state, the same heat source everywhere, heat flow through the thickness only.",),
        limitations=(
            "Faces with different cooling are in mechanical/H-1105.",
            "A setting mass that has not reached the steady state stays below these temperatures.",
        ),
        sources=(
            AHTT_SOURCE_SLAB,
            FOURIER,
        ),
        related=(
            "mechanical/H-1105",
            "mechanical/H-1102",
            "mechanical/H-1103",
        ),
        formula=_formula,
    )
)
