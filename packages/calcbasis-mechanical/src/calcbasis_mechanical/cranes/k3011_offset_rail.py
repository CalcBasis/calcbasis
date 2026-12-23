"""mechanical/K-3011 — shear and torsion of a box girder with the rail off the middle."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-3011"


def _formula(v, ctx):
    b, h, wide = v["web_distance"], v["height"], v["flange_width"]
    t1, t2, tf = v["rail_web"], v["other_web"], v["flange_thickness"]
    if wide < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange is narrower than the distance of the webs.",
            hint="Check flange_width and web_distance.",
        )
    lip = (wide - b) / 2.0
    inertia = wide * tf * h**2 / 2.0 + (t1 + t2) * h**3 / 12.0
    k = tf * h / 2.0
    # point of the flange without shear flow, from the rail web, for a section that does not twist
    zero = (h * (b + lip) / t2 - h * lip / t1 + b**2 / tf) / (h / t1 + h / t2 + 2.0 * b / tf)
    into1, into2 = k * (zero + lip), k * (b - zero + lip)
    share1 = h * (into1 + t1 * h**2 / 12.0) / inertia
    share2 = 1.0 - share1
    center = share2 * b - h * k * (zero**2 - (b - zero) ** 2) / 2.0 / inertia
    shear, side = v["shear_force"] * 1000.0, v["side_force"] * 1000.0
    torque = shear * (center - v["rail_offset"]) + side * v["side_height"]  # N·mm, adds to the rail web
    flow = torque / (2.0 * b * h)
    web1 = max(abs(shear * (into1 + part) / inertia + flow) for part in (0.0, t1 * h**2 / 8.0)) / t1
    web2 = max(abs(shear * (into2 + part) / inertia - flow) for part in (0.0, t2 * h**2 / 8.0)) / t2
    flange = max(abs(shear * k * zero / inertia + flow), abs(shear * k * (b - zero) / inertia - flow)) / tf
    torsion = 4.0 * (b * h) ** 2 / (h / t1 + h / t2 + 2.0 * b / tf)
    result = {
        "shear_center": center,
        "torque": torque / 1e6,
        "rail_web_force": (shear * share1 + flow * h) / 1000.0,
        "other_web_force": (shear * share2 - flow * h) / 1000.0,
        "torsion_flow": flow,
        "rail_web_stress": web1,
        "other_web_stress": web2,
        "flange_stress": flange,
        "torsion_constant": torsion / 1e4,
        "twist_rate": torque / (v["shear_modulus"] * 1000.0 * torsion) * 1e6,
    }
    allowed = v["allowable_shear"]
    if allowed is not None:
        worst = max(web1, web2, flange)
        result["utilization"] = 100.0 * worst / allowed
        if worst > allowed * (1.0 + 1e-9):
            ctx.warn("shear_too_high", "The largest shear stress is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Box girder with offset rail: shear and torsion",
        version="1.0.0",
        summary="Share of both webs, torsion, shear stresses and twist of a crane box girder whose rail stands over one web or anywhere off the middle.",
        keywords=(
            "offset rail box girder",
            "rail over web box girder torsion",
            "shear center box girder",
            "torsion crane girder",
            "偏轨箱形梁 扭转",
            "偏轨箱梁 剪力分配",
            "主梁 扭矩 剪流",
        ),
        inputs=(
            positive(
                "shear_force", "Vertical shear force at the section, from loads that act through the rail.", "kN", "V"
            ),
            Param(
                "rail_offset",
                "Rail from the middle of the rail web, toward the other web. Negative: outside the box.",
                unit="mm",
                symbol="x_r",
                default=0.0,
                default_reason="rail over the web",
            ),
            Param(
                "side_force",
                "Horizontal force at the rail head. Positive: it pushes from the other web toward the rail web.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="none",
            ),
            optional_zero(
                "side_height", "Height of the rail head above the middle of the box.", "mm", "h_r", "no side force"
            ),
            positive("web_distance", "Distance between the middles of both webs.", "mm", "b"),
            positive("height", "Distance between the middles of both flanges.", "mm", "h"),
            positive("flange_width", "Width of both flanges.", "mm", "B"),
            positive("flange_thickness", "Thickness of both flanges.", "mm", "t_f"),
            positive("rail_web", "Thickness of the web at the rail.", "mm", "t_1"),
            positive("other_web", "Thickness of the other web.", "mm", "t_2"),
            positive("shear_modulus", "Shear modulus of the steel.", "GPa", "G"),
            positive("allowable_shear", "Allowable shear stress.", "MPa", "τ_a", required=False),
        ),
        outputs=(
            Output("shear_center", "Shear center from the rail web.", "mm", "x_s"),
            Output("torque", "Torsion moment. Positive: it loads the rail web more.", "kN*m", "T"),
            Output("rail_web_force", "Shear force in the rail web.", "kN", "V_1"),
            Output("other_web_force", "Shear force in the other web.", "kN", "V_2"),
            Output("torsion_flow", "Shear flow from torsion.", "N/mm", "q_T"),
            Output("rail_web_stress", "Largest shear stress in the rail web.", "MPa", "τ_1"),
            Output("other_web_stress", "Largest shear stress in the other web.", "MPa", "τ_2"),
            Output("flange_stress", "Largest shear stress in the flanges between the webs.", "MPa", "τ_f"),
            Output("torsion_constant", "Torsion constant.", "cm**4", "I_t"),
            Output("twist_rate", "Twist per length.", "mrad/m", "θ'"),
            Output("utilization", "Largest shear stress over the allowable stress.", "percent", "U"),
        ),
        formulas=(
            "I = B·t_f·h²/2 + (t_1 + t_2)·h³/12, u = (B − b)/2",
            "y_0 = [h·(b + u)/t_2 − h·u/t_1 + b²/t_f]/(h/t_1 + h/t_2 + 2·b/t_f)",
            "Q_1 = t_f·h/2·(y_0 + u), Q_2 = t_f·h/2·(b − y_0 + u)",
            "k_1 = h·(Q_1 + t_1·h²/12)/I, x_s = (1 − k_1)·b − t_f·h²·[y_0² − (b − y_0)²]/(4·I)",
            "T = V·(x_s − x_r) + H·h_r, q_T = T/(2·b·h)",
            "V_1 = k_1·V + q_T·h, V_2 = (1 − k_1)·V − q_T·h",
            "τ_1 = |V·(Q_1 + t_1·h²/8)/I + q_T|/t_1, τ_2 = |V·(Q_2 + t_2·h²/8)/I − q_T|/t_2",
            "I_t = 4·b²·h²/(h/t_1 + h/t_2 + 2·b/t_f), θ' = T/(G·I_t)",
        ),
        assumptions=(
            "Both flanges are alike, and all plates are thin.",
            "Diaphragms keep the shape of the box, so that it only bends and twists.",
            "The stress in each web is checked at mid-height and at its ends, and the largest is given.",
        ),
        limitations=(
            "The load of the wheel on the web below the rail, plate buckling and bending stresses have their own pages.",
            "Warping stresses near a concentrated torque, and the shear that the side force makes in the flanges, are not covered.",
            "Own weight acts in the middle of the box. Add its shear by a second run with this rail_offset.",
        ),
        sources=(
            Source(
                title="Shear flow and torsion of a closed thin-walled box",
                license_status="own_derivation",
                note="Shear flow of the cut section, closed by the condition that the section does not twist, derived for this page.",
            ),
        ),
        related=(
            "mechanical/K-3007",
            "mechanical/K-3101",
            "mechanical/K-3102",
            "mechanical/K-2301",
            "mechanical/K-3004",
        ),
        formula=_formula,
    )
)
