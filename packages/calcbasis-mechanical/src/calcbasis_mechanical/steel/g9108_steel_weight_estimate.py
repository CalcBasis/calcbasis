"""mechanical/G-9108 — steel weight per floor area from span and load."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

DENSITY = 7850.0


CALC_ID = "mechanical/G-9108"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    shape = (1.0 - v["web_share"]) / 2.0 + v["web_share"] / 6.0
    strength, dead_live = v["design_stress"], v["design_load"]

    def beam(span, depth, line, service):
        moment = line * span**2 / 8.0 * 1e6
        by_stress = moment / (strength * shape * depth)
        inertia = 5.0 * service * (span * 1e3) ** 3 * v["deflection_ratio"] / (384.0 * 200000.0)
        by_stiffness = 2.0 * inertia / (shape * depth**2)
        return max(by_stress, by_stiffness), by_stress < by_stiffness

    length, girder = v["secondary_span"], v["primary_span"]
    first, soft_1 = beam(
        length, v["secondary_depth"], dead_live * v["secondary_spacing"], v["service_load"] * v["secondary_spacing"]
    )
    second, soft_2 = beam(girder, v["primary_depth"], dead_live * length, v["service_load"] * length)
    secondary = DENSITY * first / 1e6 / v["secondary_spacing"]
    primary = DENSITY * second / 1e6 / length
    storeys = v["storeys"]
    column = (
        DENSITY * v["storey_height"] * dead_live * (storeys + 1.0) / 2.0 / (v["column_stress_ratio"] * strength * 1e3)
    )
    total = (secondary + primary + column + v["bracing_weight"]) * (1.0 + v["connection_allowance"])
    if soft_1 or soft_2:
        ctx.warn(
            "deflection_governs", "Deflection sets the size of a beam. A deeper beam or a composite slab saves steel."
        )
    if total > 50.0:
        ctx.warn(
            "above_usual_weight",
            "The weight is above 50 kg/m². SCI P449 asks for a second look at an office frame above this value.",
        )
    out = {
        "total_weight": total,
        "secondary_weight": secondary,
        "primary_weight": primary,
        "column_weight": column,
        "secondary_area": first,
        "primary_area": second,
        "shape_factor": shape,
    }
    if v["floor_area"] is not None:
        out["tonnage"] = total * v["floor_area"] / 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel weight of a floor frame from span and load",
        version="1.0.0",
        summary="First estimate of the structural steel weight per floor area of a multi-storey frame: secondary beams, primary beams, columns, bracing and connections, from spans, depths and loads.",
        keywords=(
            "steel weight per square metre",
            "steel tonnage estimate",
            "structural steel quantity take-off early design",
            "kg per m2 steel frame",
            "steel weight psf",
            "preliminary steel tonnage",
            "用钢量估算",
            "每平方米用钢量",
            "钢结构用钢量",
            "框架 用钢量 指标",
        ),
        inputs=(
            Param("secondary_span", "Span of the secondary beams.", unit="m", symbol="L_1", **_POS),
            Param("secondary_spacing", "Spacing of the secondary beams.", unit="m", symbol="s", **_POS),
            Param("primary_span", "Span of the primary beams.", unit="m", symbol="L_2", **_POS),
            Param("secondary_depth", "Depth of the secondary beams.", unit="mm", symbol="h_1", **_POS),
            Param("primary_depth", "Depth of the primary beams.", unit="mm", symbol="h_2", **_POS),
            Param("design_load", "Factored floor load.", unit="kN/m**2", symbol="q", **_POS),
            Param(
                "service_load",
                "Floor load for the deflection check, without load factors.",
                unit="kN/m**2",
                symbol="q_s",
                **_POS,
            ),
            Param("deflection_ratio", "Span over allowed deflection, for example 360.", unit="1", symbol="n_d", **_POS),
            Param("design_stress", "Design strength of the steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "storeys", "Number of floors that the columns carry, the roof included.", unit="1", symbol="n", **_POS
            ),
            Param("storey_height", "Storey height.", unit="m", symbol="H", **_POS),
            Param(
                "column_stress_ratio",
                "Average column stress over the design strength, after buckling and rounding up of sizes.",
                unit="1",
                symbol="χ",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "web_share",
                "Part of the beam area that is web.",
                unit="1",
                symbol="ω",
                default=0.4,
                default_reason="Common starting value for a rolled I-beam. Check it with your section.",
                hard_max=0.9,
                **_POS,
            ),
            Param(
                "bracing_weight",
                "Bracing weight per floor area.",
                unit="kg/m**2",
                symbol="g_b",
                default=0.0,
                default_reason="No bracing in the sum.",
                hard_min=0.0,
            ),
            Param(
                "connection_allowance",
                "Extra weight for connections and plates, as a part of the member weight.",
                unit="1",
                symbol="c",
                default=0.0,
                default_reason="Members only.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param("floor_area", "Total floor area, for the tonnage.", unit="m**2", symbol="A", required=False, **_POS),
        ),
        outputs=(
            Output("total_weight", "Steel weight per floor area.", "kg/m**2", "g"),
            Output("tonnage", "Steel weight of the building.", "t", "G"),
            Output("secondary_weight", "Part of the secondary beams.", "kg/m**2", "g_1"),
            Output("primary_weight", "Part of the primary beams.", "kg/m**2", "g_2"),
            Output("column_weight", "Part of the columns, average over the floors.", "kg/m**2", "g_c"),
            Output("secondary_area", "Section area of a secondary beam.", "mm**2", "A_1", intermediate=True),
            Output("primary_area", "Section area of a primary beam.", "mm**2", "A_2", intermediate=True),
            Output("shape_factor", "Section modulus over area and depth.", "1", "k", intermediate=True),
        ),
        formulas=(
            "k = W/(A·h) = (1 − ω)/2 + ω/6",
            "M_1 = q·s·L_1²/8, M_2 = q·L_1·L_2²/8",
            "strength: A = M/(f·k·h)",
            "deflection: I = 5·p·L³·n_d/(384·E), A = 2·I/(k·h²)",
            "p = q_s·s for secondary, q_s·L_1 for primary beams",
            "g_1 = ρ·A_1/s, g_2 = ρ·A_2/L_1",
            "g_c = ρ·H·q·(n + 1)/(2·χ·f)",
            "g = (g_1 + g_2 + g_c + g_b)·(1 + c), G = g·A",
        ),
        assumptions=(
            "Simple beams with uniform load. The load of the secondary beams on a primary beam is spread evenly.",
            "The section is taken as two thin flanges and a web, so the section modulus follows from the area and the depth.",
            "Steel weighs 7850 kg/m³, and E is 200,000 MPa.",
            "Every floor carries the same load. The columns are sized floor by floor.",
        ),
        limitations=(
            "Real sections come in steps, so expect a somewhat higher weight.",
            "Slab decking and reinforcement are not steel frame weight and are left out.",
            "Composite beams need less steel than this. Long columns, transfer beams and moment frames need more.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Beam and column statics for uniform floor load",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Worked out for this page",
                note="Section modulus and inertia of an ideal I-section, simple beam moment and deflection, column load by floor.",
            ),
            Source(
                title="SCI P449, Best practice for designing low embodied carbon steel buildings, 2024",
                publisher="SCI (The Steel Construction Institute)",
                url="https://steelconstruction.info/upload/Wiki-Files/0/0d/SCI_P449.pdf",
                license_status="method_cited",
                section="Appendix B.1",
                note="Rule of thumb: question an office frame above 50 kg/m². Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-9102",
            "mechanical/G-9601",
            "mechanical/G-8006",
        ),
        formula=_formula,
    )
)
