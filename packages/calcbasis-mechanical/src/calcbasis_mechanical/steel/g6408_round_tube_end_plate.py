"""mechanical/G-6408 — bolted end plate at the end of a round tube in tension."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6408"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STI = Source(
    title="Steel Tube Institute, Round HSS Bolted End-Plate Connections under Axial Tension Loading (J. A. Packer)",
    publisher="Steel Tube Institute",
    url="https://steeltubeinstitute.org/wp-content/uploads/2023/01/HSS_Article_Round-HSS-Bolted-End-Plate-011322.pdf",
    license_status="method_cited",
    section="equations (1) to (6) and the worked example",
    note="Read as extracted text on 2026-12-22, with the web page of the article. Some equations are damaged in the "
    "text; they were restored so that the printed example is met: f_3 = 5.23, plate 0.608 in, 5.59 bolts. The method "
    "goes back to Igarashi (1985). Method cited; text not reproduced.",
)


def _formula(v, ctx):
    d, t, a, b = v["diameter"], v["wall_thickness"], v["edge_distance"], v["bolt_offset"]
    if t >= d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the tube allows.",
            hint="Check the diameter and the wall thickness.",
        )
    if a < 0.999 * b:
        ctx.warn("small_edge", "The method was set up for an edge distance equal to the bolt offset. Yours is smaller.")
    r1, r2, r3 = d / 2.0 + b + a, d / 2.0 + b, (d - t) / 2.0
    k1 = math.log(r2 / r3)
    k3 = k1 + 2.0
    f3 = (k3 + math.sqrt(k3**2 - 4.0 * k1)) / (2.0 * k1)
    prying = 1.0 - 1.0 / f3 + 1.0 / (f3 * math.log(r1 / r2))
    force = v["axial_force"] * 1e3
    thickness = math.sqrt(force / (0.38 * v["plate_tensile_strength"] * math.pi * f3))
    needed = force / (v["bolt_design_strength"] * 1e3) * prying
    count = max(4, math.ceil(needed - 1e-9))
    n = count if v["bolts"] is None else round(v["bolts"])
    spacing = 2.0 * r2 * math.sin(math.pi / n)
    out = {
        "plate_thickness_needed": thickness,
        "bolts_needed": float(count),
        "bolt_count_calculated": needed,
        "bolt_force": force * prying / n / 1e3,
        "bolt_circle": 2.0 * r2,
        "plate_diameter": 2.0 * r1,
        "bolt_spacing": spacing,
        "shape_factor": f3,
        "prying_factor": prying,
    }
    use = [needed / n]
    if v["plate_thickness"] is not None:
        use.append((thickness / v["plate_thickness"]) ** 2)
    if v["bolts"] is not None or v["plate_thickness"] is not None:
        out["utilization"] = max(use)
        if max(use) > 1.0 + 1e-9:
            ctx.warn("strength_exceeded", "The plate is too thin or there are too few bolts.")
    if v["bolt_diameter"] is not None and spacing < 3.0 * v["bolt_diameter"]:
        ctx.warn("bolts_too_close", "The bolts are closer than three diameters. Use fewer and larger bolts.")
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Bolted end plate of a round tube in tension: plate thickness and bolts",
        version="1.0.0",
        summary=(
            "Thickness of a round blank end plate and the number of bolts for a circular hollow section in axial "
            "tension, with prying, by the method that the Steel Tube Institute recommends."
        ),
        keywords=(
            "round HSS end plate tension",
            "CHS flange plate bolts",
            "tube splice end plate thickness",
            "circular hollow section bolted flange",
            "blank flange plate pipe brace",
            "prying force round flange",
            "圆管 端板 螺栓 受拉",
            "钢管 法兰板 厚度 螺栓数",
            "管端 端板连接",
        ),
        inputs=(
            _mm("diameter", "Outside diameter of the tube.", "D"),
            _mm("wall_thickness", "Design wall thickness of the tube.", "t"),
            _mm("bolt_offset", "Distance from the tube wall to the bolt circle.", "b"),
            _mm("edge_distance", "Distance from the bolt circle to the edge of the plate.", "a"),
            Param("axial_force", "Factored axial tension, P_u.", unit="kN", symbol="P_u", **_POS),
            Param(
                "plate_tensile_strength",
                "Specified minimum tensile strength of the plate.",
                unit="MPa",
                symbol="F_up",
                hard_min=300.0,
                hard_max=900.0,
            ),
            Param(
                "bolt_design_strength",
                "Design tensile strength of one bolt with the resistance factor, φ·B_t.",
                unit="kN",
                symbol="B_c",
                **_POS,
            ),
            Param(
                "bolts",
                "Number of bolts you want to use.",
                symbol="n",
                required=False,
                whole=True,
                hard_min=4.0,
                hard_max=60.0,
            ),
            _mm("plate_thickness", "Thickness of the plate you want to use.", "t_p", required=False),
            _mm("bolt_diameter", "Bolt diameter, to check the spacing.", "d_b", required=False, metric_thread=True),
        ),
        outputs=(
            Output("plate_thickness_needed", "Least thickness of the plate.", "mm", "t_p,min"),
            Output("bolts_needed", "Least number of bolts, not below 4.", "1", "n_min"),
            Output("bolt_count_calculated", "Number of bolts before rounding up.", "1", "n_calc"),
            Output("utilization", "Larger use of plate and bolts, for what you entered.", "1", "U"),
            Output("bolt_force", "Force in each bolt with prying.", "kN", "T_b"),
            Output("bolt_circle", "Diameter of the bolt circle.", "mm", "D_b"),
            Output("plate_diameter", "Outside diameter of the plate.", "mm", "D_p"),
            Output("bolt_spacing", "Straight distance between bolts.", "mm", "s"),
            Output("shape_factor", "Yield line factor of the plate.", "1", "f_3", intermediate=True),
            Output("prying_factor", "Bolt force over load per bolt.", "1", "q", intermediate=True),
        ),
        formulas=(
            "r_1 = D/2 + b + a, r_2 = D/2 + b, r_3 = (D − t)/2",
            "k_1 = ln(r_2/r_3), k_3 = k_1 + 2",
            "f_3 = [k_3 + √(k_3² − 4·k_1)]/(2·k_1)",
            "P_u ≤ 0.38·F_up·t_p²·π·f_3",
            "q = 1 − 1/f_3 + 1/[f_3·ln(r_1/r_2)]",
            "n ≥ P_u·q/B_c",
            "s = 2·r_2·sin(π/n)",
        ),
        assumptions=(
            "Static tension along the axis. The plate is a full disc and the bolts are evenly spaced.",
            "The factor 0.38 is one half of the resistance factor 0.75, rounded.",
            "Without a number of bolts, the bolt force and the spacing are for n_min.",
        ),
        limitations=(
            "Ring flanges, gusset stiffeners, bending and fatigue are not covered.",
            "The weld must be able to yield the tube wall. It is not checked.",
            "For slotted tube ends see mechanical/G-6207, for flanges to GB 50135 mechanical/G-6316.",
        ),
        sources=(STI,),
        related=("mechanical/G-6207", "mechanical/G-6316", "mechanical/G-6401"),
        formula=_formula,
    )
)
