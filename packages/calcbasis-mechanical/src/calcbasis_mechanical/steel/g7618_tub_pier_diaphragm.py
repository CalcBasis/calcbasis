"""mechanical/G-7618 — internal pier diaphragm of a steel tub girder, after design example 5 of the FHWA handbook."""

from __future__ import annotations

from math import hypot, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7618"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    depth, t, fy = v["diaphragm_depth"], v["diaphragm_thickness"], v["yield_strength"]
    flows, bending = {}, {}
    for stage in ("noncomposite", "composite"):
        shear, torque, area = (v[f"{stage}_{name}"] for name in ("shear", "torque", "area"))
        if torque and area is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the torque of the {stage} stage needs the enclosed area. No result is returned.",
                hint=f"Enter {stage}_area, measured between the plate centrelines.",
            )
        flows[stage] = torque * 1e6 / (2.0 * area) if torque else 0.0
        # vertical part of the torsional shear in the sloped web: flow times the vertical depth
        bending[stage] = shear - flows[stage] * depth / 1000.0
    if min(bending.values()) < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shear of the web is smaller than the part from torsion. No result is returned.",
            hint="Enter the total shear of the critical web, from bending and torsion together.",
        )
    torsion = sum(flows.values()) / t
    vertical = sum(bending.values())
    direct = vertical * 1000.0 / (depth * t)
    shear_stress = torsion + direct
    normal, moment = 0.0, None
    if v["bearing_eccentricity"] is not None:
        if v["inertia"] is None or v["extreme_distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bending stress needs inertia and extreme_distance. No result is returned.",
                hint="Enter the values of the diaphragm with its effective flange strips.",
            )
        moment = vertical * v["bearing_eccentricity"] / 1000.0
        normal = moment * 1e6 * v["extreme_distance"] / (v["inertia"] * 1e4)
    centre, circle = 0.5 * normal, hypot(0.5 * normal, shear_stress)
    combined = sqrt(normal**2 + 3.0 * shear_stress**2)
    resistance = v["shear_factor"] * v["shear_buckling_ratio"] * 0.58 * fy * depth * t / 1000.0
    out = {
        "stress_ratio": combined / fy,
        "shear_ratio": vertical / resistance,
        "combined_stress": combined,
        "shear_resistance": resistance,
        "shear_stress": shear_stress,
        "torsion_shear_stress": torsion,
        "bending_shear_stress": direct,
        "bending_shear": vertical,
        "bending_stress": normal,
        "principal_tension": centre + circle,
        "principal_compression": centre - circle,
        "noncomposite_shear_flow": flows["noncomposite"],
        "composite_shear_flow": flows["composite"],
    }
    if moment is not None:
        out["diaphragm_moment"] = moment
    if max(out["stress_ratio"], out["shear_ratio"]) > 1.0:
        ctx.warn("overstressed", "The diaphragm does not carry the load. Use a thicker plate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Internal pier diaphragm of a steel tub girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Shear stress in the diaphragm over the bearings from bending shear and torsion of the tub, before and after the deck acts, with bending over the bearing, the combined stress and the shear resistance.",
        keywords=(
            "tub girder internal diaphragm at pier",
            "steel box girder support diaphragm shear torsion",
            "St. Venant shear flow T/(2 A_o) box girder",
            "von Mises stress diaphragm web bearing",
            "钢箱梁 支点 横隔板 抗剪",
            "槽形梁 墩顶 横隔板 扭矩 剪力流",
            "箱梁 支座 横隔板 折算应力",
        ),
        inputs=(
            Param(
                "noncomposite_shear",
                "Factored shear of the critical web on the bare steel section, from bending and torsion.",
                unit="kN",
                symbol="V_1",
                hard_min=0.0,
            ),
            Param(
                "noncomposite_torque",
                "Factored torque on the bare steel section.",
                unit="kN*m",
                symbol="T_1",
                default=0.0,
                default_reason="No torque.",
                hard_min=0.0,
            ),
            Param(
                "noncomposite_area",
                "Area enclosed by the bare tub with its lateral bracing.",
                unit="mm^2",
                symbol="A_o1",
                required=False,
                **_POS,
            ),
            Param(
                "composite_shear",
                "Factored shear of the critical web on the composite section, from bending and torsion.",
                unit="kN",
                symbol="V_2",
                hard_min=0.0,
            ),
            Param(
                "composite_torque",
                "Factored torque on the composite section.",
                unit="kN*m",
                symbol="T_2",
                default=0.0,
                default_reason="No torque.",
                hard_min=0.0,
            ),
            Param(
                "composite_area",
                "Area enclosed by the tub and the deck.",
                unit="mm^2",
                symbol="A_o2",
                required=False,
                **_POS,
            ),
            Param("diaphragm_depth", "Vertical depth of the diaphragm web.", unit="mm", symbol="D", **_POS),
            Param("diaphragm_thickness", "Thickness of the diaphragm web.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength of the diaphragm.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "bearing_eccentricity",
                "Distance from the middle of the girder web to the bearing centreline. Without it, bending is left out.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Moment of inertia of the diaphragm with its effective flange strips.",
                unit="cm^4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param(
                "extreme_distance",
                "Distance from the neutral axis to the edge of the diaphragm web.",
                unit="mm",
                symbol="c",
                required=False,
                **_POS,
            ),
            Param(
                "shear_buckling_ratio",
                "Ratio of the shear buckling resistance to the shear yield strength of the diaphragm, from mechanical/G-7182.",
                unit="1",
                symbol="C",
                default=1.0,
                default_reason="Stocky diaphragm web.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for shear.",
                unit="1",
                symbol="φ_v",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("stress_ratio", "Combined stress over the yield strength.", "1", "U_σ"),
            Output("shear_ratio", "Shear over the shear resistance.", "1", "U_V"),
            Output("combined_stress", "Combined stress after von Mises.", "MPa", "σ_c"),
            Output("shear_resistance", "Design shear resistance of the diaphragm.", "kN", "φ_v·V_n"),
            Output("shear_stress", "Total shear stress.", "MPa", "f_v"),
            Output("torsion_shear_stress", "Shear stress from torsion.", "MPa", "f_vT", intermediate=True),
            Output("bending_shear_stress", "Shear stress from bending of the tub.", "MPa", "f_vb", intermediate=True),
            Output("bending_shear", "Vertical shear from bending of the tub.", "kN", "V_b", intermediate=True),
            Output(
                "bending_stress", "Bending stress in the diaphragm over the bearing.", "MPa", "σ_y", intermediate=True
            ),
            Output("diaphragm_moment", "Moment in the diaphragm over the bearing.", "kN*m", "M_d", intermediate=True),
            Output("principal_tension", "Larger principal stress.", "MPa", "σ_1", intermediate=True),
            Output("principal_compression", "Smaller principal stress.", "MPa", "σ_2", intermediate=True),
            Output(
                "noncomposite_shear_flow", "Shear flow from torsion of the bare tub.", "N/mm", "q_1", intermediate=True
            ),
            Output(
                "composite_shear_flow",
                "Shear flow from torsion of the composite section.",
                "N/mm",
                "q_2",
                intermediate=True,
            ),
        ),
        formulas=(
            "q_i = T_i/(2·A_oi), i = 1 (steel tub), 2 (composite)",
            "V_b = Σ(V_i − q_i·D)",
            "f_v = Σq_i/t_w + V_b/(D·t_w)",
            "M_d = V_b·a, σ_y = M_d·c/I",
            "σ_1, σ_2 = σ_y/2 ± √[(σ_y/2)² + f_v²]",
            "σ_c = √(σ_1² − σ_1·σ_2 + σ_2²) = √(σ_y² + 3·f_v²) ≤ F_y",
            "V_b ≤ φ_v·V_n = φ_v·C·0.58·F_y·D·t_w",
        ),
        assumptions=(
            "The tub stands on two bearings. The whole shear of each web goes through the diaphragm.",
            "Shear from torsion and from bending add up in the critical web.",
            "The access hole is not included.",
        ),
        limitations=(
            "For one bearing under the tub the bending stress matters more. Enter the eccentricity and the section values.",
            "The bearing stiffeners must be checked separately. See mechanical/G-7187.",
            "The example enters both principal stresses as positive and prints 44.05 ksi. With the right sign of the smaller one the combined stress is 33.7 ksi.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "curved_tub",
                "7.12.1 (pages 110 to 115)",
                "The example gives 2.56, 15.46, 18.02 and 12.66 ksi and a resistance of 2,262 kip.",
            ),
        ),
        related=(
            "mechanical/G-7182",
            "mechanical/G-7187",
            "mechanical/G-5405",
        ),
        formula=_formula,
    )
)
