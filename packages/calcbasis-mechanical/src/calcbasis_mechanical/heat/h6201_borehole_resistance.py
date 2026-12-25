"""mechanical/H-6201 — thermal resistance of a borehole heat exchanger."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import coefficient, positive, scope_error
from ._convection import AHTT_TURBULENT, FLUID, gnielinski, prandtl, reynolds, smooth_friction

CALC_ID = "mechanical/H-6201"


ZANCHINI = Source(
    title="A fast and accurate semi-analytical method to determine the thermal response of bore fields",
    publisher="E. Zanchini and F. Zanchini, arXiv 2412.07557",
    year=2024,
    license_status="method_cited",
    section="Section 4, equations 41 to 56, table 1",
    url="https://arxiv.org/abs/2412.07557",
    note="Read for the expressions of Hellström for a single U-tube, those of Zeng and others for a double U-tube with "
    "their misprints put right, and the results of eight boreholes used as verification cases.",
)


def _formula(v, ctx):
    outer, inner = v["pipe_diameter"] / 1000.0, (v["pipe_diameter"] - 2.0 * v["wall"]) / 1000.0
    rb, ro, s = v["borehole_diameter"] / 2000.0, outer / 2.0, v["spacing"] / 2000.0
    double = v["tubes"] == "double"
    if inner <= 0.0:
        raise scope_error(CALC_ID, "the wall fills the pipe.", "Check pipe_diameter and wall.")
    if s < ro * (math.sqrt(2.0) if double else 1.0) * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the pipes overlap.", "Give a larger spacing.")
    if s + ro > rb * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the pipes do not fit into the borehole.", "Check spacing and diameters.")
    k, flow = v["conductivity"], v["flow"] / 60000.0
    stream = flow * v["density"] * v["specific_heat"]
    fluid = {**v, "velocity": flow / (2.0 if double else 1.0) / (math.pi / 4.0 * inner**2)}
    re, pr = reynolds(fluid, inner), prandtl(v)
    film = v["inner_coefficient"]
    if film is None:
        film = (gnielinski(re, pr, smooth_friction(re)) if re >= 2300.0 else 4.364) * k / inner
        if 2300.0 <= re < 4000.0:
            ctx.warn("transition", "The flow in the pipe may be laminar or turbulent.")
        elif re < 2300.0:
            ctx.warn("laminar", "The flow in the pipe is laminar: the film adds much to the resistance.")
    pipe = 1.0 / (math.pi * inner * film) + math.log(outer / inner) / (2.0 * math.pi * v["pipe_conductivity"])
    grout, ground = v["grout_conductivity"], v["ground_conductivity"]
    sigma = (grout - ground) / (grout + ground)
    out = {"pipe_resistance": pipe, "film_coefficient": film, "reynolds": re}
    if double:
        part = 1.0 / (2.0 * math.pi * grout)
        r11 = part * (math.log(rb / ro) - sigma * math.log((rb**2 - s**2) / rb**2)) + pipe
        r12 = part * (math.log(rb / (math.sqrt(2.0) * s)) - sigma / 2.0 * math.log((rb**4 + s**4) / rb**4))
        r13 = part * (math.log(rb / (2.0 * s)) - sigma * math.log((rb**2 + s**2) / rb**2))
        section = (r11 + r13 + 2.0 * r12) / 4.0
        inside = 2.0 * (r12 + r13) / (r11 - r13) + 1.0
        if section <= 0.0 or inside <= 0.0:
            raise scope_error(CALC_ID, "the line source formulas fail for these sizes.", "Check the conductivities.")
        eta = v["depth"] / (2.0 * stream * section) * math.sqrt(inside)
    else:
        bend = sigma * math.log(rb**4 / (rb**4 - s**4))
        section = (math.log(rb / ro) + math.log(rb / (2.0 * s)) + bend) / (4.0 * math.pi * grout) + pipe / 2.0
        legs = (math.log(2.0 * s / ro) + sigma * math.log((rb**2 + s**2) / (rb**2 - s**2))) / (math.pi * grout)
        legs += 2.0 * pipe
        if section <= 0.0 or legs <= 0.0:
            raise scope_error(CALC_ID, "the line source formulas fail for these sizes.", "Check the conductivities.")
        out["short_circuit_resistance"] = legs
        eta = v["depth"] / (stream * math.sqrt(legs * section))
    whole = section * eta / math.tanh(eta)
    if whole > 1.5 * section:
        ctx.warn(
            "short_circuit", "Heat passes between the legs: a larger flow or spacing makes better use of the borehole."
        )
    out.update(borehole_resistance=section, effective_resistance=whole, mean_resistance=(section + whole) / 2.0)
    if v["heat_rate"] is not None:
        out["fluid_difference"] = v["heat_rate"] * whole
        out["through_difference"] = v["heat_rate"] * v["depth"] / stream
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Borehole heat exchanger: thermal resistance with one or two U-tubes",
        version="1.0.0",
        summary=(
            "Resistance between the fluid and the wall of a grouted borehole with a single or double U-tube, the "
            "short circuit between the legs over the depth, and the temperature difference for a given heat rate."
        ),
        keywords=(
            "borehole thermal resistance",
            "U-tube borehole resistance",
            "ground heat exchanger resistance",
            "effective borehole resistance",
            "double U-tube borehole",
            "grout conductivity effect",
            "钻孔热阻",
            "地埋管钻孔内热阻",
            "单U地埋管",
            "双U地埋管",
            "有效钻孔热阻",
            "回填料导热系数影响",
        ),
        inputs=(
            Param("tubes", "One U-tube, or two U-tubes in parallel.", kind="choice", choices=("single", "double")),
            positive("borehole_diameter", "Diameter of the borehole.", "mm", "D_b"),
            positive("pipe_diameter", "Outside diameter of the pipe.", "mm", "d_o"),
            positive("wall", "Wall of the pipe.", "mm", "e"),
            positive("spacing", "Distance between the axes of two pipes opposite each other.", "mm", "c_s"),
            positive("pipe_conductivity", "Thermal conductivity of the pipe.", "W/(m*K)", "k_p"),
            positive("grout_conductivity", "Thermal conductivity of the grout.", "W/(m*K)", "k_b"),
            positive("ground_conductivity", "Thermal conductivity of the ground.", "W/(m*K)", "k_s"),
            positive("depth", "Length of the borehole.", "m", "H"),
            positive("flow", "Flow of the fluid through the borehole, both U-tubes together.", "L/min", "V"),
            *FLUID,
            coefficient(
                "inner_coefficient",
                "Heat transfer coefficient in the pipe; left out, it is worked out.",
                "h_i",
                required=False,
            ),
            Param(
                "heat_rate",
                "Heat given to the ground per length of the borehole; negative if taken from it.",
                unit="W/m",
                symbol="q_l",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "borehole_resistance",
                "Resistance from the fluid to the wall of the borehole in one cross-section.",
                "m*K/W",
                "R_b",
            ),
            Output("effective_resistance", "The same on the mean of the inlet and outlet temperature.", "m*K/W", "R_e"),
            Output(
                "mean_resistance",
                "Mean of both, near the value on the mean temperature along the pipes.",
                "m*K/W",
                "R_m",
            ),
            Output("pipe_resistance", "Resistance of the film and the wall of one pipe.", "m*K/W", "R_p"),
            Output("short_circuit_resistance", "Resistance between the two legs of a single U-tube.", "m*K/W", "R_a"),
            Output("film_coefficient", "Heat transfer coefficient in the pipe.", "W/(m**2*K)", "h_p"),
            Output("reynolds", "Reynolds number in the pipe.", "1", "Re"),
            Output(
                "fluid_difference",
                "Mean of inlet and outlet temperature less the temperature of the wall of the borehole.",
                "delta_degC",
                "Δt_f",
            ),
            Output("through_difference", "Inlet less outlet temperature.", "delta_degC", "Δt_i"),
        ),
        formulas=(
            "R_p = 1/(π·d_i·h_p) + ln(d_o/d_i)/(2·π·k_p), d_i = d_o − 2·e",
            "σ_b = (k_b − k_s)/(k_b + k_s), r_b = D_b/2, r_o = d_o/2, s = c_s/2",
            "R_b = 1/(4·π·k_b)·{ln(r_b/r_o) + ln(r_b/(2·s)) + σ_b·ln[r_b⁴/(r_b⁴ − s⁴)]} + R_p/2 (single)",
            "R_a = 1/(π·k_b)·{ln(2·s/r_o) + σ_b·ln[(r_b² + s²)/(r_b² − s²)]} + 2·R_p (single)",
            "R_e = R_b·η·coth η, η = H/[c·ρ·V·(R_a·R_b)^(1/2)] (single)",
            "R_11 = 1/(2·π·k_b)·{ln(r_b/r_o) − σ_b·ln[(r_b² − s²)/r_b²]} + R_p (double)",
            "R_12 = 1/(2·π·k_b)·{ln[r_b/(2^(1/2)·s)] − σ_b/2·ln[(r_b⁴ + s⁴)/r_b⁴]} (double)",
            "R_13 = 1/(2·π·k_b)·{ln[r_b/(2·s)] − σ_b·ln[(r_b² + s²)/r_b²]} (double)",
            "R_b = (R_11 + R_13 + 2·R_12)/4 (double)",
            "η = H/(2·c·ρ·V·R_b)·[2·(R_12 + R_13)/(R_11 − R_13) + 1]^(1/2) (double)",
            "R_m = (R_b + R_e)/2",
            "Δt_f = q_l·R_e, Δt_i = q_l·H/(c·ρ·V)",
        ),
        assumptions=(
            "The pipes stand evenly around the axis of the borehole, in a grout that fills all of it.",
            "The heat stored in the borehole is left out: the values hold some hours after a change.",
            "The two U-tubes are fed in parallel, with the inlets side by side.",
            "The wall of the borehole has one temperature over the depth.",
            (
                "The film coefficient is that of fully developed flow: Nu = 4.364 below Re = 2300, else the equation "
                "of Gnielinski for smooth pipes."
            ),
        ),
        limitations=(
            (
                "The line source formulas agreed with finite element results within 3 % in the source. They lose "
                "accuracy when the pipes touch each other or the wall of the borehole."
            ),
            "Pipes in a real borehole do not stay in place without spacers. Take a small spacing to be safe.",
            "Boreholes filled with ground water and coaxial pipes need other formulas.",
            "The resistance of the ground itself has to be added: it grows with time.",
        ),
        sources=(
            ZANCHINI,
            AHTT_TURBULENT,
        ),
        related=(
            "mechanical/H-6203",
            "mechanical/H-6204",
            "mechanical/H-2101",
            "mechanical/H-6205",
        ),
        formula=_formula,
    )
)
