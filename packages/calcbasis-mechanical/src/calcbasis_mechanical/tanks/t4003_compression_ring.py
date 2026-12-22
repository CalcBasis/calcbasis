"""mechanical/T-4003 — compression area at the roof-to-shell joint of a tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORROSION, DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive
from ._pressure import ROOF_WEIGHT, check_internal

CALC_ID = "mechanical/T-4003"


def _formula(v, ctx):
    d, allowance = v["diameter"], v["corrosion_allowance"]
    slope = math.radians(v["roof_slope"])
    if not 0.0 < v["roof_slope"] < 90.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slope of the roof at the shell has to lie between 0° and 90°.",
            hint="A slope of 1:16 is 3.58°.",
        )
    shell, roof = v["shell_thickness"] - allowance, v["roof_thickness"] - allowance
    ring = v["ring_thickness"]
    if min(shell, roof) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing is left of a plate after corrosion.",
            hint="Shell and roof plate have to be thicker than corrosion_allowance.",
        )
    out, down = v["ring_width"], v["ring_depth"]
    if (out > 0.0) != (ring > 0.0) or (down > 0.0 and ring <= 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an angle or bar needs ring_width and ring_thickness.",
            hint="Leave ring_width, ring_depth and ring_thickness out for a joint without a ring.",
        )
    radius = 500.0 * d  # mm
    along = radius / math.sin(slope)
    shell_width = 0.6 * math.sqrt(radius * shell)
    roof_width = min(0.3 * math.sqrt(along * roof), 300.0)
    if v["ring_position"] == "on_top":
        shell_area = max(shell_width - down, 0.0) * shell
    else:
        shell_area = shell_width * shell
    # An angle has two legs that share a corner; a flat bar has only the outstanding width.
    ring_area = out * ring + max(down - ring, 0.0) * ring
    area = shell_area + roof_width * roof + ring_area
    result = {
        "area": area,
        "shell_width": shell_width,
        "roof_width": roof_width,
        "shell_area": shell_area,
        "roof_area": roof_width * roof,
        "ring_area": ring_area,
        "roof_radius": along / 1000.0,
    }
    least_leg, least_thickness = (50.0, 5.0) if d <= 11.0 else (50.0, 6.0) if d <= 18.0 else (75.0, 10.0)
    result["least_leg"], result["least_angle_thickness"] = least_leg, least_thickness
    if ring > 0.0:
        limit = 250.0 * ring / math.sqrt(v["yield_strength"])
        result["width_limit"] = limit
        if out > limit * (1.0 + 1e-9):
            ctx.warn("leg_too_wide", f"The free width of {out:g} mm is more than 250·t/√F_y = {limit:.4g} mm.")
    if ring < least_thickness * (1.0 - 1e-9) or min(out, down) < least_leg * (1.0 - 1e-9):
        ctx.warn(
            "small_top_angle",
            f"A supported cone roof needs a top angle of at least {least_leg:g} × {least_leg:g} × {least_thickness:g} mm. "
            "Self-supporting and frangible roofs may have less.",
        )
    needs = [v["roof_load_area"]]
    if v["internal_pressure"] > 0.0:
        check_internal(CALC_ID, v["internal_pressure"])
        net = v["internal_pressure"] - 1.27 * v["roof_weight"] / d**2
        by_pressure = max(200.0 * d**2 * net / (v["yield_strength"] * math.tan(slope)), 0.0)
        result["pressure_area"] = by_pressure
        needs.append(by_pressure)
    needed = max(needs)
    if needed > 0.0:
        result["required_area"] = needed
        result["utilization"] = 100.0 * needed / area
        if needed > area * (1.0 + 1e-9):
            ctx.warn("area_too_small", f"The joint has {area:.4g} mm² and needs {needed:.4g} mm². Add a larger ring.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 compression ring at the roof-to-shell joint",
        version="1.0.0",
        summary=(
            "Area of roof plate, shell and top angle that carries the ring force at the edge of a tank roof, against the area needed "
            "for internal pressure and for roof loads."
        ),
        keywords=(
            "compression ring area",
            "roof-to-shell junction area",
            "participating area Figure F-2",
            "tank top angle size",
            "compression area internal pressure",
            "罐顶抗压环",
            "包边角钢",
            "罐顶罐壁连接面积",
            "承压圈截面积",
        ),
        inputs=(
            DIAMETER,
            Param("roof_slope", "Slope of the roof to the horizontal at the shell.", unit="deg", symbol="θ"),
            positive("shell_thickness", "Nominal thickness of the top shell course.", "mm", "t_c"),
            positive("roof_thickness", "Nominal thickness of the roof plate.", "mm", "t_h"),
            CORROSION,
            positive("yield_strength", "Smallest yield strength of the parts at the joint.", "MPa", "F_y"),
            optional_zero(
                "ring_width", "Horizontal width of the top angle or bar.", "mm", "L_e", "a joint without angle or bar"
            ),
            optional_zero("ring_depth", "Vertical leg of the top angle, 0 for a flat bar.", "mm", "L_v", "a flat bar"),
            optional_zero("ring_thickness", "Thickness of the angle or bar.", "mm", "t_a", "no angle or bar"),
            Param(
                "ring_position",
                "Whether the angle laps the shell plate or is butt-welded on top of it.",
                kind="choice",
                choices=("lapped", "on_top"),
                default="lapped",
                default_reason="the common detail a of Figure F-2",
            ),
            optional_zero("internal_pressure", "Design internal pressure.", "kPa", "P_i", "no internal pressure"),
            ROOF_WEIGHT,
            optional_zero(
                "roof_load_area",
                "Area needed for the loads on a self-supporting roof, from mechanical/T-4001 or T-4002.",
                "mm**2",
                "A_L",
                "a supported roof",
            ),
        ),
        outputs=(
            Output("area", "Area that resists the ring force.", "mm**2", "A"),
            Output("required_area", "Area needed.", "mm**2", "A_req"),
            Output("utilization", "Needed over existing area.", "percent", "η"),
            Output("pressure_area", "Area needed for the internal pressure.", "mm**2", "A_P"),
            Output("shell_width", "Height of shell that takes part.", "mm", "w_c"),
            Output("roof_width", "Width of roof plate that takes part.", "mm", "w_h"),
            Output("shell_area", "Part of the shell.", "mm**2", "A_c"),
            Output("roof_area", "Part of the roof plate.", "mm**2", "A_h"),
            Output("ring_area", "Part of the angle or bar.", "mm**2", "A_a"),
            Output("roof_radius", "Length of the normal to the roof, from the tank axis.", "m", "R_2"),
            Output("width_limit", "Largest free width of the angle or bar.", "mm", "L_max"),
            Output("least_leg", "Smallest leg of the top angle of a supported cone roof.", "mm", "L_min"),
            Output("least_angle_thickness", "Smallest thickness of this top angle.", "mm", "t_min"),
        ),
        formulas=(
            "R_c = D/2, R_2 = R_c/sin θ",
            "w_c = 0.6·√(R_c·(t_c − CA)), w_h = min(0.3·√(R_2·(t_h − CA)), 300 mm)",
            "A_c = w_c·(t_c − CA), for an angle on top of the shell (w_c − L_v)·(t_c − CA), A_h = w_h·(t_h − CA)",
            "A_a = t_a·(L_e + L_v − t_a), for a flat bar t_a·L_e, A = A_c + A_h + A_a",
            "A_P = 200·D²·(P_i − 1.27·D_LR/D²)/(F_y·tan θ), D in m, P_i in kPa, D_LR in kN, F_y in MPa",
            "A_req = max(A_P, A_L), η = A_req/A, L_max = 250·t_a/√F_y",
            "L_min and t_min: 50 and 5 mm up to 11 m diameter, 50 and 6 mm up to 18 m, 75 and 10 mm above",
        ),
        assumptions=(
            "R_c is taken as half the nominal diameter.",
            "Where the angle laps the shell, the greater thickness of the lap is not used for w_c, which is safe.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Covers details a to h of Figure F-2: angle or bar at the top of the shell. Thickened shell plates and a thick roof ring "
            "(details i and k) are left out.",
            "For a frangible roof the area has to stay below a limit instead; see mechanical/T-4005.",
        ),
        sources=(
            api650(
                "Figure F-2, F.5 and 5.1.5.9 e", "Widths that take part, area needed for pressure, smallest top angles."
            ),
        ),
        related=("mechanical/T-4001", "mechanical/T-4006", "mechanical/T-4005"),
        formula=_formula,
    )
)
