"""mechanical/T-1202 — loads on a fixed tank roof and their combinations (API 650, 5.2.1 and Appendix R)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, WIND_SPEED, api650, optional_zero, positive

CALC_ID = "mechanical/T-1202"


def _formula(v, ctx):
    dead, live, outside = v["dead_load"], v["live_load"], v["external_pressure"]
    inside, test = v["internal_pressure"], v["test_pressure"]
    if live < 0.72:
        ctx.warn("live_load_low", "API 650, 5.2.1 f never allows a roof live load below 0.72 kPa.")
    even = 0.84 * v["ground_snow"]
    drift = even if v["roof_type"] == "cone_up_to_10_degrees" else 1.5 * even
    wind = 1.44 * (v["wind_speed"] / 190.0) ** 2
    share = 0.4 if inside == 0.0 else max(0.4, min(1.0, v["operating_pressure"] / inside))

    def down(load):
        return max(dead + load + 0.4 * outside, dead + outside + 0.4 * load)

    even_total, drift_total = down(max(live, even)), down(max(live, drift))
    ups = (inside - dead, test - dead, wind + share * inside - dead)
    up = max(ups)
    return {
        "balanced_total": even_total,
        "unbalanced_total": drift_total,
        "net_uplift": max(up, 0.0),
        "governing_uplift": 1.0 + ups.index(up) if up > 0.0 else 0.0,
        "balanced_snow": even,
        "unbalanced_snow": drift,
        "wind_uplift": wind,
        "pressure_factor": share,
        "wind_and_vacuum": dead + 0.4 * outside,
        "seismic_total": dead + 0.1 * even,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 roof loads and load combinations",
        version="1.0.0",
        summary="Snow, live load, vacuum, gas pressure and wind uplift on the fixed roof of a storage tank, and the load combinations of API 650, Appendix R that press the roof down or lift it.",
        keywords=(
            "API 650 load combinations",
            "Appendix R load combinations",
            "tank roof design load",
            "tank roof snow and live load",
            "tank roof wind uplift",
            "储罐载荷组合",
            "罐顶设计载荷",
            "罐顶活载与雪载",
            "API 650 附录 R",
        ),
        inputs=(
            positive("dead_load", "Weight of roof plates and structure over the plan area.", "kPa", "D_L"),
            Param(
                "live_load",
                "Roof live load over the plan area.",
                unit="kPa",
                symbol="L_r",
                default=1.0,
                default_reason="the smallest live load of API 650, 5.2.1 f",
                hard_min=0.0,
            ),
            optional_zero("ground_snow", "Snow load on the ground, 50-year value.", "kPa", "S_g", "no snow"),
            Param(
                "roof_type",
                "Cone roof with a slope up to 10°, or any other roof, for the unbalanced snow.",
                kind="choice",
                choices=("cone_up_to_10_degrees", "other"),
                default="other",
                default_reason="on the safe side",
            ),
            Param(
                "external_pressure",
                "Design external pressure (vacuum).",
                unit="kPa",
                symbol="P_e",
                default=0.25,
                default_reason="the smallest value of API 650, 5.2.1 b; enter 0 for tanks with circulation vents",
                hard_min=0.0,
                hard_max=6.9,
            ),
            optional_zero("internal_pressure", "Design gas pressure.", "kPa", "P_i", "open vents", hard_max=18.0),
            optional_zero(
                "operating_pressure",
                "Normal gas pressure in service.",
                "kPa",
                "P_o",
                "the smallest pressure factor of 0.4 counts",
                hard_max=18.0,
            ),
            optional_zero(
                "test_pressure", "Gas pressure in the pressure test.", "kPa", "P_t", "no test", hard_max=30.0
            ),
            WIND_SPEED,
        ),
        outputs=(
            Output("balanced_total", "Largest load down, with even snow or live load.", "kPa", "T"),
            Output("unbalanced_total", "Largest load down, with unbalanced snow.", "kPa", "U"),
            Output("net_uplift", "Largest net load up, 0 if the weight wins.", "kPa", "p_u"),
            Output("governing_uplift", "Case that lifts most: 1 gas, 2 test, 3 wind with gas, 0 none.", "1", "i"),
            Output("balanced_snow", "Balanced design snow load.", "kPa", "S_b"),
            Output("unbalanced_snow", "Unbalanced design snow load, on a sector of 135°.", "kPa", "S_u"),
            Output("wind_uplift", "Wind uplift on the roof.", "kPa", "W_u"),
            Output("pressure_factor", "Share of the gas pressure next to wind or earthquake.", "1", "F_p"),
            Output("wind_and_vacuum", "Load down next to wind on the shell, wind uplift left out.", "kPa", "p_d"),
            Output("seismic_total", "Weight of the roof in an earthquake, gas pressure left out.", "kPa", "p_E"),
        ),
        formulas=(
            "S_b = 0.84·S_g, S_u = S_b for cones up to 10°, otherwise 1.5·S_b",
            "W_u = 1.44 kPa·(V/190 km/h)²",
            "T = max(D_L + X + 0.4·P_e, D_L + P_e + 0.4·X), X = max(L_r, S_b)",
            "U in the same way with X = max(L_r, S_u)",
            "F_p = max(0.4, P_o/P_i), p_u = max(P_i, P_t, W_u + F_p·P_i) − D_L, not below 0",
            "p_d = D_L + 0.4·P_e, p_E = D_L + 0.1·S_b",
        ),
        assumptions=(
            "All loads are per area of the plan. The load on a sloped plate is a little smaller.",
            "The weight is the corroded weight where it holds the roof down, and the full weight where it presses. Run the calculation twice if they differ much.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Combinations for a floating roof hung from the fixed roof (R.1 g) and point loads are not included.",
            "API 650 also limits wind plus gas uplift to 1.6 times the pressure P of F.4.1. This limit is not used here.",
            "Snow and wind by API 650 are simple rules. A national code may ask for more.",
        ),
        sources=(
            api650("5.2.1 and Appendix R", "Smallest loads, snow factors, wind uplift, and combinations (a) to (f)."),
        ),
        related=("mechanical/T-4001", "mechanical/T-4101", "mechanical/T-4102", "mechanical/T-5201"),
        formula=_formula,
    )
)
