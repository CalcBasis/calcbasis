"""mechanical/G-8207 — surge girder (plate) or surge truss beside a crane runway girder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8207"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Composite section of flange, plate and edge member in lateral bending; pin-jointed truss with parallel chords "
    "(strength of materials)",
    license_status="own_derivation",
    note="Area, centroid and second moment by summing parts with the parallel axis theorem. Chord force = lateral moment "
    "over the chord distance, diagonal force = lateral shear over the sine of its angle. Deflection of a simple span "
    "with a parabolic moment diagram, 5·M·L²/(48·E·I).",
)
GB50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development, China",
    license_status="method_cited",
    section="B.1.2; commentary 11.1.3",
    note="Lateral deflection limit of 1/2200 of the span for the surge structure of class A7 and A8 cranes, from one "
    "largest crane. The limit is only named in a warning; it is not applied to other cranes.",
)


def _need(v, names, system):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a surge {system} needs {', '.join(missing)}.",
            hint="Give the listed inputs or change the system.",
        )


def _formula(v, ctx):
    width, thickness = v["flange_width"], v["flange_thickness"]
    flange = width * thickness
    offset, edge = v["edge_member_offset"], v["edge_member_area"]
    span, lateral = v["span"], v["lateral_moment"] * 1e6  # N·mm
    vertical = v["vertical_moment"] * 1e6 / v["girder_top_modulus"]
    out = {"vertical_stress": vertical}

    if v["system"] == "plate":
        _need(
            v, ("plate_width", "plate_thickness", "plate_offset", "edge_member_inertia", "edge_member_outer"), "plate"
        )
        plate = v["plate_width"] * v["plate_thickness"]
        if v["plate_offset"] + v["plate_width"] / 2.0 > offset + v["edge_member_outer"] + 1e-6:
            raise CalcError(
                "invalid_input",
                f"{CALC_ID}: the plate reaches past the outer face of the edge member.",
                hint="Measure plate_offset and edge_member_offset from the axis of the crane girder.",
            )
        parts = (
            (flange, 0.0, thickness * width**3 / 12.0),
            (plate, v["plate_offset"], v["plate_thickness"] * v["plate_width"] ** 3 / 12.0),
            (edge, offset, v["edge_member_inertia"]),
        )
        area = sum(a for a, _, _ in parts)
        centroid = sum(a * y for a, y, _ in parts) / area
        inertia = sum(i + a * (y - centroid) ** 2 for a, y, i in parts)
        flange_stress = lateral * (centroid + width / 2.0) / inertia
        edge_stress = lateral * (offset + v["edge_member_outer"] - centroid) / inertia
        out |= {"centroid": centroid, "second_moment": inertia}
    else:
        _need(v, ("diagonal_angle",), "truss")
        chord = lateral / offset
        inertia = flange * edge / (flange + edge) * offset**2
        flange_stress = chord / flange + v["chord_local_moment"] * 1e6 / (thickness * width**2 / 6.0)
        edge_stress = chord / edge
        out |= {
            "chord_force": chord / 1e3,
            "diagonal_force": v["lateral_shear"] / math.sin(math.radians(v["diagonal_angle"])),
            "second_moment": inertia,
        }

    deflection = 5.0 * lateral / v["lateral_load_factor"] * span**2 / (48.0 * v["elastic_modulus"] * inertia)
    out |= {
        "flange_stress": vertical + flange_stress,
        "edge_stress": edge_stress,
        "lateral_flange_stress": flange_stress,
        "lateral_deflection": deflection,
    }
    if deflection:
        out["span_over_deflection"] = span / deflection
        if span / deflection < 2200.0:
            ctx.warn(
                "deflection_above_1_2200",
                "The lateral deflection is above 1/2200 of the span, the limit of GB 50017-2017 B.1.2 for one crane of "
                "class A7 or A8.",
            )
    if v["design_strength"] is not None:
        out["utilization"] = max(out["flange_stress"], edge_stress) / v["design_strength"]
        if out["utilization"] > 1.0:
            ctx.warn("stress_exceeded", "A stress is above the design strength.")
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Surge girder or surge truss of a crane runway",
        version="1.0.0",
        summary=(
            "Stresses and lateral deflection of the horizontal structure that takes crane side thrust: a plate between the "
            "top flange of the runway girder and an edge member, or a horizontal truss. The top flange stress adds the "
            "vertical bending of the girder."
        ),
        keywords=(
            "surge girder",
            "surge plate crane runway",
            "crane girder lateral thrust plate",
            "horizontal truss crane girder",
            "crane walkway plate lateral bending",
            "制动梁",
            "制动桁架",
            "制动板 吊车梁",
            "吊车横向水平力 上翼缘",
        ),
        inputs=(
            Param(
                "system",
                "Plate that joins the flange and the edge member, or truss with diagonals.",
                kind="choice",
                choices=("plate", "truss"),
            ),
            _mm("span", "Span of the runway girder.", "L"),
            _mm("flange_width", "Width of the top flange of the runway girder.", "b_f"),
            _mm("flange_thickness", "Thickness of the top flange.", "t_f"),
            _mm(
                "edge_member_offset",
                "Distance from the axis of the runway girder to the centroid of the edge member, such as a channel.",
                "s",
            ),
            Param("edge_member_area", "Area of the edge member.", unit="mm^2", symbol="A_e", **_POS),
            Param(
                "vertical_moment",
                "Vertical moment of the runway girder at the same section.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "girder_top_modulus",
                "Section modulus of the runway girder at its top flange, with bolt holes taken off.",
                unit="mm^3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "lateral_moment",
                "Lateral moment from the crane side thrust.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
            ),
            _mm("plate_width", "Width of the surge plate. Plate system.", "b_p", required=False),
            _mm("plate_thickness", "Thickness of the surge plate. Plate system.", "t_p", required=False),
            _mm(
                "plate_offset",
                "Distance from the girder axis to the plate centre. Plate system.",
                "s_p",
                required=False,
            ),
            Param(
                "edge_member_inertia",
                "Second moment of area of the edge member about its own vertical axis. Plate system.",
                unit="mm^4",
                symbol="I_e",
                required=False,
                hard_min=0.0,
            ),
            _mm(
                "edge_member_outer",
                "Distance from the centroid of the edge member to its outer face. Plate system.",
                "c_e",
                required=False,
            ),
            Param(
                "diagonal_angle",
                "Angle between the diagonal and the chords. Truss system.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=15.0,
                hard_max=90.0,
            ),
            Param(
                "lateral_shear",
                "Lateral shear in the panel. Truss system.",
                unit="kN",
                symbol="V_y",
                default=0.0,
                default_reason="No shear given.",
                hard_min=0.0,
            ),
            Param(
                "chord_local_moment",
                "Lateral moment of the top flange between the truss joints from a wheel thrust. Truss system.",
                unit="kN*m",
                symbol="M_loc",
                default=0.0,
                default_reason="Wheel thrust acts at the joints.",
                hard_min=0.0,
            ),
            Param(
                "lateral_load_factor",
                "Load factor contained in the lateral moment. The deflection is found without it.",
                symbol="γ",
                default=1.0,
                default_reason="The deflection is found with the moment as given.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "design_strength",
                "Design strength or allowable stress of the steel.",
                unit="MPa",
                symbol="f",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value for steel in GB 50017-2017.",
                **_POS,
            ),
        ),
        outputs=(
            Output("flange_stress", "Largest top flange stress, vertical and lateral bending.", "MPa", "σ_f"),
            Output("edge_stress", "Stress in the edge member.", "MPa", "σ_e"),
            Output("utilization", "Larger stress over the design strength.", "1", "U"),
            Output("lateral_deflection", "Lateral deflection at midspan.", "mm", "δ"),
            Output("span_over_deflection", "Span over the lateral deflection.", "1", "L/δ"),
            Output("chord_force", "Chord force of the truss.", "kN", "N"),
            Output("diagonal_force", "Force in the diagonal.", "kN", "D"),
            Output("vertical_stress", "Top flange stress from vertical bending.", "MPa", "σ_x", intermediate=True),
            Output("lateral_flange_stress", "Flange stress from lateral bending.", "MPa", "σ_y", intermediate=True),
            Output("second_moment", "Lateral second moment of area.", "mm^4", "I", intermediate=True),
            Output("centroid", "Centroid of the plate system from the girder axis.", "mm", "y_c", intermediate=True),
        ),
        formulas=(
            "σ_f = M_x/W_x + σ_y",
            "Plate: σ_y = M_y·(y_c + b_f/2)/I",
            "Plate: σ_e = M_y·(s + c_e − y_c)/I",
            "Truss: N = M_y/s, σ_y = N/(b_f·t_f) + 6·M_loc/(t_f·b_f²)",
            "Truss: σ_e = N/A_e, D = V_y/sin α",
            "δ = 5·(M_y/γ)·L²/(48·E·I)",
        ),
        assumptions=(
            "Flange, plate and edge member act together over the whole span; their connections carry the shear flow.",
            "The runway girder is a simple span. Its web and bottom flange give no lateral stiffness.",
            "The deflection uses a parabolic moment diagram and, for a truss, only the chords.",
        ),
        limitations=(
            "Vertical load on the walkway plate and edge member, local wheel stress in the web and fatigue are not included.",
            "Buckling of the compressed flange, edge member and diagonals, and connection forces, need their own checks.",
        ),
        sources=(STATICS, GB50017),
        related=("mechanical/G-8205", "mechanical/G-8202", "mechanical/G-8203"),
        formula=_formula,
    )
)
