"""mechanical/T-5204 — self-supporting tank roof and its edge ring under external pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORROSION, DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive
from ._pressure import MODULUS, VACUUM, check_vacuum, roof_pressure
from ._pressure import ROOF_LOADS as LOADS

CALC_ID = "mechanical/T-5204"


def _formula(v, ctx):
    d, vacuum, e = v["diameter"], v["external_pressure"], v["elastic_modulus"]
    check_vacuum(CALC_ID, vacuum)
    load = roof_pressure(v["dead_load"], v["live_load"], v["snow_load"], vacuum)
    cone = v["roof_type"] == "cone"
    shape = v["roof_slope"] if cone else v["dish_radius"]
    if shape is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a {v['roof_type']} roof needs {'roof_slope' if cone else 'dish_radius'}.",
            hint="Cone roofs are given by their slope, dome and umbrella roofs by their radius.",
        )
    if cone:
        if not 9.5 - 1e-9 <= shape <= 37.0 + 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: API 650 allows self-supporting cone roofs with a slope of 9.5° to 37°, not {shape:g}°.",
                hint="A flatter roof has to be carried by rafters and columns.",
            )
        sine, tangent = math.sin(math.radians(shape)), math.tan(math.radians(shape))
        thickness = 83.0 * d / sine * math.sqrt(load / (1.72 * e))
        needed = 125.0 * load * d**2 / (v["allowable_stress"] * tangent)
    else:
        if not 0.8 * d * (1.0 - 1e-9) <= shape <= 1.2 * d * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the radius of a dome or umbrella roof has to lie between 0.8·D and 1.2·D, not {shape:g} m.",
                hint=f"For this tank that is {0.8 * d:.4g} m to {1.2 * d:.4g} m.",
            )
        thickness = 141.0 * shape * math.sqrt(load / e)
        needed = 300.0 * load * shape * d / v["allowable_stress"]
    allowance = v["corrosion_allowance"]
    required = max(thickness + allowance, 5.0)
    given = v["roof_thickness"]
    used = (given if given is not None else required) - allowance
    if used <= 0.0 or v["shell_thickness"] <= allowance:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing is left of a plate after corrosion.",
            hint="Shell and roof plate have to be thicker than corrosion_allowance.",
        )
    if used > 12.5 * (1.0 + 1e-9):
        ctx.warn("too_thick", "Appendix V allows at most 12.5 mm of corroded roof plate. Support or stiffen the roof.")
    roof_width = 13.4 * math.sqrt(d * used / sine) if cone else 19.0 * math.sqrt(shape * used)
    shell = v["shell_thickness"] - allowance
    shell_width = 13.4 * math.sqrt(d * shell)
    ring = needed - shell * shell_width - used * roof_width
    result = {
        "design_pressure": load,
        "required_thickness": required,
        "calculated_thickness": thickness,
        "ring_region_area": needed,
        "roof_width": roof_width,
        "shell_width": shell_width,
        "ring_area_required": max(ring, 0.0),
        "area_balance": -ring,
    }
    if given is not None:
        result["utilization"] = 100.0 * required / given
        if required > given * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The roof plate needs {required:.4g} mm, more than the given {given:g} mm.")
    if v["ring_area"] < ring * (1.0 - 1e-9):
        ctx.warn("ring_too_small", f"Roof and shell do not reach the needed area. The ring needs {ring:.4g} mm².")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix V roof under external pressure",
        version="1.0.0",
        summary=(
            "Plate thickness of a self-supporting cone, dome or umbrella roof under partial vacuum with live load or snow, and the "
            "ring area needed where the roof meets the shell."
        ),
        keywords=(
            "tank roof external pressure",
            "roof thickness vacuum",
            "dome roof vacuum tank",
            "Appendix V roof",
            "top tension ring area",
            "罐顶外压",
            "真空罐顶厚度",
            "负压拱顶",
        ),
        inputs=(
            DIAMETER,
            Param(
                "roof_type",
                "Shape of the roof. Umbrella roofs follow the same formulas as domes.",
                kind="choice",
                choices=("cone", "dome"),
            ),
            Param("roof_slope", "Slope of a cone roof to the horizontal.", unit="deg", symbol="θ", required=False),
            positive("dish_radius", "Radius of a dome or umbrella roof.", "m", "R", required=False),
            VACUUM,
            *LOADS,
            MODULUS,
            positive(
                "allowable_stress",
                "Smallest allowable tensile stress of roof plate, shell and ring.",
                "MPa",
                "f",
            ),
            positive("shell_thickness", "Nominal thickness of the top shell course.", "mm", "t_s1"),
            positive(
                "roof_thickness",
                "Nominal thickness of the roof plate. Left out, the needed thickness is taken.",
                "mm",
                "t_n",
                required=False,
            ),
            CORROSION,
            optional_zero("ring_area", "Area of the angle or bar at the joint.", "mm**2", "A_a", "no ring"),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal thickness of the roof plate.", "mm", "t_req"),
            Output("calculated_thickness", "Thickness against buckling, without corrosion allowance.", "mm", "t_r"),
            Output("design_pressure", "Total design pressure on the roof.", "kPa", "P_r"),
            Output("ring_region_area", "Area needed in the whole joint.", "mm**2", "A_req"),
            Output("ring_area_required", "Area that the ring has to add.", "mm**2", "A_st"),
            Output("area_balance", "Area of roof and shell strips above the needed area.", "mm**2", "ΔA"),
            Output("roof_width", "Width of roof plate that takes part.", "mm", "X_r"),
            Output("shell_width", "Height of shell that takes part.", "mm", "X_s"),
            Output("utilization", "Needed over given nominal thickness.", "percent", "η"),
        ),
        formulas=(
            "P_r = max(D_L + X + 0.4·P_e, D_L + P_e + 0.4·X), X = max(L_r, S)",
            "Cone: t_r = 83·D/sin θ·√(P_r/(1.72·E)), A_req = 125·P_r·D²/(f·tan θ), X_r = 13.4·√(D·t/sin θ)",
            "Dome: t_r = 141·R·√(P_r/E), A_req = 300·P_r·R·D/f, X_r = 19·√(R·t)",
            "X_s = 13.4·√(D·t_s), t_s = t_s1 − CA, t = t_n − CA (t_req − CA if t_n is not given)",
            "A_st = max(A_req − t_s·X_s − t·X_r, 0), ΔA = t_s·X_s + t·X_r − A_req",
            "t_req = max(t_r + CA, 5 mm), η = t_req/t_n; lengths D, R in m, t in mm, P_r in kPa, E and f in MPa",
        ),
        assumptions=("Smooth plates without stiffeners, carried only by the shell.",),
        limitations=(
            OTHER_EDITIONS,
            "The roof must also meet the basic design; see mechanical/T-4001 and mechanical/T-4002.",
            "Roofs on rafters and columns are designed as beams or membranes and are not covered.",
        ),
        sources=(
            api650(
                "V.3.1, V.7.2 and V.7.3, 5.10.5 and 5.10.6",
                "Thickness, needed area and widths of the joint in SI units.",
            ),
        ),
        related=("mechanical/T-5201", "mechanical/T-4001", "mechanical/T-4002"),
        formula=_formula,
    )
)
