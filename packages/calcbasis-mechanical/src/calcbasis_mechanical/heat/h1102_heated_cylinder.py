"""mechanical/H-1102 — rod or tube with a uniform heat source."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FOURIER, coefficient, positive, scope_error, temperature

CALC_ID = "mechanical/H-1102"


def _formula(v, ctx):
    k, source = v["conductivity"], v["heat_source"]
    ro, ri = v["outer_diameter"] / 2000.0, v["inner_diameter"] / 2000.0
    inside = v["cooled_side"] == "inside"
    if ri >= ro:
        raise scope_error(CALC_ID, "the inner diameter is not smaller than the outer one.", "Check the diameters.")
    if inside and ri == 0.0:
        raise scope_error(CALC_ID, "a solid rod has no inside to cool.", "Give the inner diameter.")

    def spread(r):
        if inside:
            return ro**2 / 2.0 * math.log(r / ri) - (r**2 - ri**2) / 4.0
        return (ro**2 - r**2) / 4.0 - (ri**2 / 2.0 * math.log(ro / r) if ri > 0.0 else 0.0)

    per_length = source * math.pi * (ro - ri) * (ro + ri)
    flux = per_length / (2.0 * math.pi * (ri if inside else ro))
    film = flux / v["coefficient"] if v["coefficient"] is not None else 0.0
    surface = v["fluid_temperature"] + film
    rise = source * max(spread(ro if inside else ri), 0.0) / k
    out = {
        "surface_temperature": surface,
        "highest_temperature": surface + rise,
        "heat_per_length": per_length,
        "heat_flux": flux,
        "inner_rise": rise,
        "film_rise": film,
    }
    if v["diameter"] is not None:
        r = v["diameter"] / 2000.0
        if not ri <= r <= ro:
            raise scope_error(CALC_ID, "the diameter wanted lies outside the material.", "Take one in the wall.")
        out["diameter_temperature"] = surface + source * spread(r) / k
    if v["temperature_limit"] is not None:
        room = v["temperature_limit"] - v["fluid_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the limit is not above the coolant.", "Raise the limit or cool more deeply.")
        if film + rise > 0.0:
            out["largest_heat_source"] = source * room / (film + rise)
        if out["highest_temperature"] > v["temperature_limit"]:
            ctx.warn("too_hot", "The hottest place exceeds the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rod or tube with a uniform heat source: highest temperature",
        version="1.0.0",
        summary=(
            "Highest temperature and temperature at any radius of a solid or hollow cylinder that releases heat "
            "evenly: electric heaters, fuel rods, coils, tubes heated by a current. A tube is cooled outside or "
            "inside, its other side insulated."
        ),
        keywords=(
            "heat generation in a cylinder",
            "rod internal heat generation",
            "fuel rod centre temperature",
            "electrically heated tube",
            "内热源圆柱",
            "圆棒发热中心温度",
            "燃料棒中心温度",
            "电加热管壁温",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter.", "mm", "D_o"),
            Param(
                "inner_diameter",
                "Inner diameter, 0 for a solid rod.",
                unit="mm",
                symbol="D_i",
                required=False,
                default=0.0,
                default_reason="solid rod",
                hard_min=0.0,
            ),
            Param(
                "cooled_side",
                "Side of a tube that is cooled; the other is insulated.",
                kind="choice",
                choices=("outside", "inside"),
                required=False,
                default="outside",
                default_reason="a rod is cooled outside",
            ),
            positive("heat_source", "Heat released per volume.", "W/m**3", "q_v"),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            temperature(
                "fluid_temperature",
                "Temperature of the coolant when its coefficient is given, else of the cooled surface.",
                "t_f",
            ),
            coefficient("coefficient", "Surface coefficient on the cooled surface.", "h", required=False),
            Param(
                "diameter",
                "Diameter at which the temperature is wanted.",
                unit="mm",
                symbol="D_x",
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
                "highest_temperature", "Highest temperature: on the axis, or at the insulated surface.", "degC", "t_m"
            ),
            Output("heat_per_length", "Heat released per metre.", "W/m", "q_l"),
            Output("heat_flux", "Heat flux through the cooled surface.", "W/m**2", "q_A"),
            Output("inner_rise", "Rise from the surface to the hottest place.", "delta_degC", "Δt_k"),
            Output("film_rise", "Rise from the coolant to the surface.", "delta_degC", "Δt_h"),
            Output("diameter_temperature", "Temperature at the diameter wanted.", "degC", "t_x"),
            Output("largest_heat_source", "Heat source that brings the hottest place to the limit.", "W/m**3", "q_m"),
        ),
        formulas=(
            "q_l = q_v·π·(D_o² − D_i²)/4, q_A = q_l/(π·D_s), D_s the cooled diameter",
            "Δt_h = q_A/h, t_s = t_f + Δt_h",
            (
                "G_c(r) = (r_o² − r²)/4 − (r_i²/2)·ln(r_o/r) (cooled outside), (r_o²/2)·ln(r/r_i) − (r² − r_i²)/4 "
                "(cooled inside)"
            ),
            "t_x = t_s + q_v·G_c(D_x/2)/k",
            "t_m = t_s + Δt_k, Δt_k = q_v·G_c(r_m)/k, r_m the insulated radius or the axis",
            "q_m = q_v·(t_l − t_f)/(t_m − t_f)",
        ),
        assumptions=("Steady state, the same heat source everywhere, heat flow in the radial direction only.",),
        limitations=(
            "A tube cooled on both sides is not covered.",
            "The heat source must not depend on the temperature; the resistance of a metal rises with it.",
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1101",
            "mechanical/H-1103",
        ),
        formula=_formula,
    )
)
