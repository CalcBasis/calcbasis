"""mechanical/A-8305 — pit depth in aluminium over time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._en1999 import passes, positive

CALC_ID = "mechanical/A-8305"


def _formula(v, ctx):
    power = v["exponent"]
    constant = v["measured_depth"] / v["measured_time"] ** power
    depth = constant * v["time"] ** power
    out = {"pit_depth": depth, "constant": constant, "growth": depth / v["measured_depth"]}
    if v["time"] > 10.0 * v["measured_time"]:
        ctx.warn(
            "long_extrapolation", "The time is more than ten times as long as the measurement. Measure again later."
        )
    if v["wall_thickness"] is not None:
        out["perforation_time"] = (v["wall_thickness"] / constant) ** (1.0 / power)
        out["utilization"] = depth / v["wall_thickness"]
        passes(ctx, out["utilization"], "The wall")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Growth of pits in aluminium over time (cube root law)",
        version="1.0.0",
        summary=(
            "Depth of the deepest pit in aluminium after a given time, from one measured pit depth and the cube root law, and "
            "the time until a wall is pitted through."
        ),
        keywords=(
            "aluminium pitting corrosion depth over time",
            "cube root law pit depth Godard",
            "time to perforation aluminium wall pitting",
            "pit growth aluminium water exposure",
            "铝合金 点蚀深度 随时间",
            "点蚀 立方根 规律 穿孔时间",
            "铝 孔蚀 寿命估算",
        ),
        inputs=(
            positive(
                "measured_depth", "Depth of the deepest pit found on a sample in the same water or air.", "mm", "d_1"
            ),
            positive("measured_time", "Time that this sample was exposed.", "year", "t_1"),
            positive("time", "Time for which the depth is wanted.", "year", "t"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "s", required=False),
            positive(
                "exponent",
                "Exponent of the time.",
                "1",
                "m",
                hard_max=1.0,
                default=1.0 / 3.0,
                default_reason="The cube root law that Aziz and Godard found for aluminium in water.",
            ),
        ),
        outputs=(
            Output("pit_depth", "Largest pit depth after that time.", "mm", "d"),
            Output("perforation_time", "Time from the start until the wall is pitted through.", "year", "t_s"),
            Output("utilization", "Pit depth over wall thickness.", "1", "U"),
            Output("growth", "Pit depth over the measured one.", "1", "g"),
            Output("constant", "Pit depth after one year.", "mm", "K", intermediate=True),
        ),
        formulas=(
            "K = d_1/t_1^m, t in years",
            "d = K·t^m, m = 1/3",
            "g = (t/t_1)^m",
            "t_s = (s/K)^(1/m)",
            "U = d/s",
        ),
        assumptions=(
            "The alloy, the water and the temperature stay the same as for the sample.",
            "With the cube root law a wall of twice the thickness lasts eight times as long.",
        ),
        limitations=(
            "An estimate for planning inspections, not a proof of safety. Pits scatter, and a larger surface has deeper pits.",
            "Contact with steel or copper, and chlorides that build up, make pits grow faster than this.",
        ),
        sources=(
            Source(
                title="Criteria for Corrosion Protection of Aluminum-Clad Spent Nuclear Fuel in Interim Wet Storage (J. P. Howell), "
                "WSRC-MS-99-00601, with the cube root law of Aziz and Godard",
                publisher="Westinghouse Savannah River Company, for the US Department of Energy",
                license_status="public_domain",
                section="Section on pitting, equation for d",
                note="Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-8302", "mechanical/A-8306", "mechanical/A-8301"),
        formula=_formula,
    )
)
