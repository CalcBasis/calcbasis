"""mechanical/J-9009 — charring of timber in a natural fire (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_PARAMETRIC_SCOPE, en1995_fire, wrong

CALC_ID = "mechanical/J-9009"


def _formula(v, ctx):
    root = v["opening_factor"] / v["absorptivity"] * 1160.0 / 0.04
    rate = 1.5 * v["notional_rate"] * (0.2 * root - 0.04) / (0.16 * root + 0.08)
    if rate <= 0.0:
        raise wrong(CALC_ID, "the charring rate is not positive.", "Check opening_factor and absorptivity.")
    even = 0.009 * v["fire_load"] / v["opening_factor"]
    time = 5.0 * even if v["time"] is None else v["time"]

    def char(t):
        if t <= even:
            return rate * t
        if t <= 3.0 * even:
            return rate * (1.5 * t - t**2 / (4.0 * even) - even / 4.0)
        return 2.0 * rate * even

    depth, final, width = char(time), 2.0 * rate * even, v["width"]
    left, high = width - 2.0 * depth, v["depth"] - depth
    if even > 40.0 * (1.0 + 1e-9):
        ctx.warn("long_heating", "The rule is for a heating time of at most 40 min.")
    if depth > min(width, v["depth"]) / 4.0 * (1.0 + 1e-9):
        ctx.warn("deep_char", "The rule is for char of at most a quarter of width and depth.")
    out = {
        "char_depth": depth,
        "final_char_depth": final,
        "charring_rate": rate,
        "heating_time": even,
        "wall_factor": root**2,
        "residual_width": max(left, 0.0),
        "residual_depth": max(high, 0.0),
    }
    if left <= 0.0 or high <= 0.0:
        ctx.warn("burnt_through", "Nothing of the member is left.")
        return out
    if width < 130.0:
        ctx.warn("narrow_member", "The strength factor is only given for members from 130 mm of width.")
        return out

    def hot(t):  # equation 4.2 with the perimeter in m and the area in m²
        side, tall = width - 2.0 * char(t), v["depth"] - char(t)
        return 1.0 - (side + 2.0 * tall) / (side * tall) * 1000.0 / 200.0

    share = min(max((time / even - 3.0) / 2.0, 0.0), 1.0)
    late = 1.0 - 3.2 * final / width
    factor = hot(time) if share == 0.0 else (1.0 - share) * hot(3.0 * even) + share * late
    out["strength_factor"] = max(factor, 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Charring of timber in a natural fire (Eurocode 5)",
        version="1.0.0",
        summary="Charring rate, depth and strength factor of a bare softwood beam in a natural fire with cooling, from the openings, walls and fire load of the room.",
        keywords=(
            "parametric fire",
            "natural fire",
            "charring",
            "opening factor",
            "fire load",
            "参数火灾",
            "自然火灾",
            "炭化",
            "火荷载",
            "开口系数",
            "EN 1995-1-2",
            "fire",
            "抗火",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "opening_factor",
                "Opening factor O = A_v·√h_eq/A_t of the room.",
                unit="m**0.5",
                symbol="O",
                hard_min=0.02,
                hard_max=0.20,
            ),
            Param(
                "absorptivity",
                "Thermal absorptivity √(ρ·c·λ) of walls, floor and ceiling.",
                unit="J/(m**2*s**0.5*K)",
                symbol="b_t",
                hard_min=100.0,
                hard_max=2200.0,
            ),
            Param(
                "fire_load",
                "Design fire load per area of all surfaces around the room.",
                unit="MJ/m**2",
                symbol="q_t,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notional_rate",
                "Notional charring rate in the standard fire.",
                unit="mm/min",
                symbol="β_n",
                required=False,
                default=0.8,
                default_reason="solid softwood from 290 kg/m³",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time",
                "Time from the start. Without it the end of the charring.",
                unit="min",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("char_depth", "Depth of the char at this time.", "mm", "d_char"),
            Output("final_char_depth", "Depth of the char after the fire.", "mm", "d_end"),
            Output("charring_rate", "Charring rate while the fire grows.", "mm/min", "β_par"),
            Output("heating_time", "Time with an even charring rate.", "min", "t_0"),
            Output("wall_factor", "Factor for openings and walls.", "1", "Γ"),
            Output("residual_width", "Width that is left, both sides charred.", "mm", "b_r"),
            Output("residual_depth", "Depth that is left, one side charred.", "mm", "h_r"),
            Output("strength_factor", "Factor for the bending strength of what is left.", "1", "k_mod,fi"),
        ),
        formulas=(
            "Γ = (O/b_t)²/(0.04/1160)²",
            "β_par = 1.5·β_n·(0.2·√Γ - 0.04)/(0.16·√Γ + 0.08)",
            "t_0 = 0.009·q_t,d/O",
            "d_char = β_par·t; β_par·(1.5·t - t²/(4·t_0) - t_0/4) after t_0; 2·β_par·t_0 after 3·t_0",
            "k_mod,fi = 1 - p/(200·A_r) up to 3·t_0, 1 - 3.2·d_char/b at 5·t_0",
        ),
        assumptions=(
            "The beam is bare softwood, bends about its strong axis and burns on three sides.",
            "Between three and five times the heating time the strength factor follows a straight line; after that it stays.",
        ),
        limitations=(
            EC5_PARAMETRIC_SCOPE,
            "Openings from 0.02 to 0.20 m^0.5, a heating time of at most 40 min, and char of at most a quarter of the section.",
            "The strength factor needs a width of at least 130 mm.",
            "The wood stays hot after the flames: the lowest strength comes late, in the cooling phase.",
            "Heavy timber that takes part in the fire adds to the fire load.",
        ),
        sources=(en1995_fire("Annex A and 4.2.3", "Equations A.1 to A.8 and 4.2."),),
        related=(
            "mechanical/J-9005",
            "mechanical/J-9006",
            "mechanical/J-9012",
        ),
        formula=_formula,
    )
)
