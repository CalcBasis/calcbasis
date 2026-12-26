"""mechanical/H-6003 — temperature of the ground beside buried pipes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6003"


LINES = own(
    "Line sources and their images",
    "The rise at the point is the sum of the logarithmic potentials of all pipes and of their images above the surface.",
)
C81 = Source(
    title="CJJ/T 81-2013 Technical specification for directly buried hot-water heating pipeline in city (城镇供热直埋热水管道技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
    year=2013,
    license_status="method_cited",
    section="Clause 4.1.2, note",
    url="https://www.yuanlin8.com/guifan/nuantong/e11f7715.html",
    note="Read for the rise allowed at power cables beside a hot-water line: at most 10 °C for 10 kV and 5 °C for 35 to 110 kV at any time of the year. Its own equation is not used.",
)


def _formula(v, ctx):
    k_g, x, z = v["ground_conductivity"], v["point_position"], v["point_depth"]
    film = k_g / v["surface_coefficient"] if v["surface_coefficient"] is not None else 0.0
    parts = []
    for i, row in enumerate(v["pipes"], 1):
        radius, depth = row["diameter"] / 2000.0, row["depth"]
        if depth <= radius:
            raise scope_error(CALC_ID, f"pipe {i} is not wholly in the ground.", "Give the depth of the axis.")
        r = math.hypot(x - row["position"], z - depth)
        if r < radius * (1.0 - 1e-9):
            raise scope_error(CALC_ID, f"the point lies inside pipe {i}.", "Move the point into the ground.")
        image = math.hypot(x - row["position"], z + depth + 2.0 * film)
        parts.append(row["heat_loss"] / (2.0 * math.pi * k_g) * math.log(image / r))
    rise, sizes = sum(parts), [abs(p) for p in parts]
    out = {"point_temperature": v["ground_temperature"] + rise, "rise": rise}
    if out["point_temperature"] < -273.15:
        raise scope_error(CALC_ID, "the result lies below absolute zero.", "Check the heat losses.")
    if sum(sizes) > 0.0:
        out["main_share"] = max(sizes) / sum(sizes)
        out["main_pipe"] = sizes.index(max(sizes)) + 1
    if v["allowed_rise"] is not None:
        out["utilization"] = rise / v["allowed_rise"]
        if rise > v["allowed_rise"]:
            ctx.warn("too_warm", "The ground warms up more than allowed: raise the distance or the insulation.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ground temperature near buried hot pipes",
        version="1.0.0",
        summary=(
            "Temperature of the ground at a point near one or several buried pipes that give off heat, for "
            "example at a power cable, a water main or the roots of trees beside a heating line, with the share "
            "of each pipe."
        ),
        keywords=(
            "soil temperature near buried pipe",
            "ground temperature around district heating pipes",
            "cable near heating pipe temperature",
            "soil temperature field buried pipes",
            "heating of soil by pipeline",
            "土壤温度 直埋管",
            "直埋管道 周围土壤温度",
            "电缆与热力管 间距",
            "管道 土壤温升",
            "多管直埋 温度场",
        ),
        inputs=(
            Param(
                "pipes",
                "The pipes: position across the line, depth of the axis, outside diameter and heat loss.",
                kind="table",
                fields=(
                    Param("position", "Position across the line, from any fixed point.", unit="m", symbol="x_i"),
                    positive("depth", "Depth of the axis.", "m", "H_i"),
                    positive("diameter", "Outside diameter over the jacket.", "mm", "D_i"),
                    Param(
                        "heat_loss",
                        "Heat loss per metre, for example from mechanical/H-6001; negative for a cold pipe.",
                        unit="W/m",
                        symbol="q_i",
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
            Param("point_position", "Position of the point, from the same fixed point.", unit="m", symbol="x"),
            Param("point_depth", "Depth of the point; 0 at the surface.", unit="m", symbol="z", hard_min=0.0),
            positive("ground_conductivity", "Thermal conductivity of the ground.", "W/(m*K)", "k_g"),
            temperature(
                "ground_temperature", "Undisturbed temperature of the ground at the depth of the pipes.", "t_g"
            ),
            positive(
                "surface_coefficient",
                "Surface coefficient between the ground and the air; left out, the surface of the ground keeps its temperature.",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            positive(
                "allowed_rise",
                "Rise allowed at the point, for example 10 K for cables of 10 kV and 5 K for 35 to 110 kV.",
                "delta_degC",
                "Δt_a",
                required=False,
            ),
        ),
        outputs=(
            Output("point_temperature", "Temperature of the ground at the point.", "degC", "t_p"),
            Output("rise", "Rise above the undisturbed ground.", "delta_degC", "Δt"),
            Output("main_share", "Share of the pipe that adds most.", "1", "x_m"),
            Output("main_pipe", "Number of that pipe in the table.", "1", "i_m"),
            Output("utilization", "Rise over the allowed rise.", "1", "u"),
        ),
        formulas=(
            "r_i = √[(x − x_i)² + (z − H_i)²], r'_i = √[(x − x_i)² + (z + H_i + 2·k_g/h)²]",
            "Δt_i = q_i/(2·π·k_g)·ln(r'_i/r_i)",
            "Δt = Σ Δt_i, t_p = t_g + Δt",
            "x_m = |Δt_i|_max/Σ|Δt_i|, u = Δt/Δt_a",
        ),
        assumptions=(
            "Steady state; the ground is even and its conductivity constant.",
            "Each pipe acts like a line source at its axis with its image above the surface.",
            "The film at the ground surface counts as an added layer of k_g/h.",
        ),
        limitations=(
            "Heat losses are inputs: pipes close together lower each other's loss, see mechanical/H-6001.",
            "Ground dried out by a hot line conducts less, and the temperature near it rises.",
            (
                "Close beside two pipes the line sources are an approximation: 0.7 m from a pair of 315 mm the rise "
                "is 3 % above a numerical solution."
            ),
            ("The heat of the cable itself is not in the result unless the cable is entered as a pipe with its loss."),
        ),
        sources=(
            LINES,
            C81,
        ),
        related=(
            "mechanical/H-6001",
            "mechanical/H-6004",
            "mechanical/P-812",
            "mechanical/H-6106",
        ),
        formula=_formula,
    )
)
