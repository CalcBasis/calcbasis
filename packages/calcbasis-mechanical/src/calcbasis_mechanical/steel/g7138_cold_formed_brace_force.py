"""mechanical/G-7138 — brace forces of cold-formed C- and Z-beams and studs, AISI S100-16 C2 and S240-20 B3.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import basis_param, s100, s240

CALC_ID = "mechanical/G-7138"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def point_share(distance, spacing):
    """Part of a point load that goes to the brace, by its distance from the brace."""
    x = distance / spacing
    if x <= 0.3:
        return 1.0
    return 1.4 * (1.0 - x) if x <= 1.0 else 0.0


def _formula(v, ctx):
    depth, spacing = v["depth"], v["brace_spacing"]
    if v["section_type"] == "Z":
        if v["inertia"] is None or v["product_of_inertia"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a Z-section needs inertia and product_of_inertia. No result is returned.",
                hint="Take both for the full section about the axes square to and along the web.",
            )
        k = v["product_of_inertia"] / (2.0 * v["inertia"])
        web = 0.0
    else:
        if v["shear_centre_distance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a C-section needs shear_centre_distance. No result is returned.",
                hint="It is the distance from the shear centre to the middle of the web.",
            )
        k, web = 0.0, v["shear_centre_distance"]
    ex = web + v["load_offset"]
    ey = v["load_height"] if v["load_height"] is not None else depth / 2.0

    def pair(fx, fy):
        torsion = (fy * ex - fx * ey) / depth
        return fy * k - fx / 2.0 + torsion, fy * k - fx / 2.0 - torsion

    length = spacing / 1e3
    uniform = pair(v["line_load_x"] * length, v["line_load_y"] * length)
    px = py = 0.0
    for row in v["point_loads"] or ():
        share = point_share(row["distance"], spacing)
        px, py = px + share * row["force_x"], py + share * row["force_y"]
    point = pair(px, py)
    one, two = (1.5 * a + b for a, b in zip(uniform, point, strict=True))
    out = {"flange_force_1": one, "flange_force_2": two, "governing_flange_force": max(abs(one), abs(two))}
    axial = 0.0
    if v["axial_force"]:
        axial = (0.02 if v["member"] == "stud" else 0.01) * v["axial_force"]
        n = v["brace_count"]
        if n is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: brace_count is needed with an axial force. No result is returned.",
                hint="Enter the number of equally spaced braces between the ends of the member.",
            )
        need = {"ASD": 2.0, "LRFD": 1.0 / 0.75, "LSD": 1.0 / 0.70}[v["design_basis"]]
        out["axial_brace_force"] = axial
        out["brace_stiffness"] = 2.0 * (4.0 - 2.0 / n) / spacing * need * v["axial_force"]
    out["brace_force"] = out["governing_flange_force"] + axial
    out["anchor_force"] = out["brace_force"] * v["member_count"]
    out["torsion_arm"] = ex
    out["section_factor"] = k
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brace forces of cold-formed steel C- and Z-beams, studs and columns (AISI S100, S240)",
        version="1.0.0",
        summary=(
            "Force in the braces at the two flanges of a C- or Z-section without sheathing, from uniform and point loads, with "
            "the force and stiffness for bracing an axial load, and the force that a row of members adds up."
        ),
        keywords=(
            "brace force C-section Z-section cold-formed beam",
            "bridging force steel stud wall",
            "purlin girt bracing AISI S100 C2.2.1",
            "stud bridging 2 percent axial load AISI S240",
            "column brace stiffness AISI C2.3",
            "冷弯薄壁型钢 C形 Z形 檩条 支撑力",
            "轻钢龙骨 墙骨 横撑 支撑力",
            "AISI S100 侧向支撑 刚度",
        ),
        inputs=(
            basis_param(),
            Param("section_type", "C-section or Z-section.", kind="choice", choices=("C", "Z")),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("brace_spacing", "Distance between the braces.", unit="mm", symbol="a", **_POS),
            Param(
                "shear_centre_distance",
                "C-section: distance from the shear centre to the middle of the web.",
                unit="mm",
                symbol="m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "inertia",
                "Z-section: second moment of area of the full section about the axis square to the web.",
                unit="cm^4",
                symbol="I_x",
                required=False,
                **_POS,
            ),
            Param(
                "product_of_inertia",
                "Z-section: product of inertia of the full section, positive with a flange in the quadrant +x, +y.",
                unit="cm^4",
                symbol="I_xy",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "line_load_y",
                "Uniform load along the web, positive from the centre towards flange 1.",
                unit="kN/m",
                symbol="w_y",
                default=0.0,
                default_reason="No uniform load.",
            ),
            Param(
                "line_load_x",
                "Uniform load square to the web, positive towards the tip of flange 1.",
                unit="kN/m",
                symbol="w_x",
                default=0.0,
                default_reason="Load in the plane of the web.",
            ),
            Param(
                "point_loads",
                "Point loads near the brace, with their distance from it.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param("distance", "Distance from the brace.", unit="mm", symbol="l", hard_min=0.0),
                    Param("force_y", "Force along the web.", unit="kN", symbol="P_y"),
                    Param("force_x", "Force square to the web.", unit="kN", symbol="P_x"),
                ),
            ),
            Param(
                "load_offset",
                "Distance of the load from the middle of the web, positive towards the tip of flange 1.",
                unit="mm",
                symbol="e_w",
                default=0.0,
                default_reason="Load in the plane of the web.",
            ),
            Param(
                "load_height",
                "Height of the load above the shear centre. Left out: at flange 1, half the depth.",
                unit="mm",
                symbol="e_sy",
                required=False,
            ),
            Param(
                "axial_force",
                "Compression in the member.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="A beam without axial force.",
                hard_min=0.0,
            ),
            Param(
                "member",
                "Wall stud (2 % of the axial force, AISI S240) or another member (1 %, AISI S100).",
                kind="choice",
                choices=("stud", "other"),
                default="stud",
                default_reason="The larger share.",
            ),
            Param(
                "brace_count",
                "Number of equally spaced braces between the ends of the member.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            Param(
                "member_count",
                "Number of members between two anchor points of the brace line.",
                unit="1",
                symbol="n_m",
                whole=True,
                hard_min=1.0,
                default=1,
                default_reason="The brace of one member.",
            ),
        ),
        outputs=(
            Output("brace_force", "Brace force at the worse flange, with the axial part.", "kN", "P_b"),
            Output("anchor_force", "Force that the row of members adds up at the anchor.", "kN", "P_anc"),
            Output("flange_force_1", "Brace force at flange 1.", "kN", "P_L1"),
            Output("flange_force_2", "Brace force at flange 2.", "kN", "P_L2"),
            Output("axial_brace_force", "Brace force from the axial force.", "kN", "P_rb"),
            Output("brace_stiffness", "Least stiffness of one brace for the axial force.", "kN/mm", "β_rb"),
            Output("governing_flange_force", "Greater size of the two forces.", "kN", "P_L", intermediate=True),
            Output("torsion_arm", "Distance of the load from the shear centre.", "mm", "e_sx", intermediate=True),
            Output("section_factor", "Factor of the section.", "1", "K'", intermediate=True),
        ),
        formulas=(
            "P_L1 = f·(W_y·K' − W_x/2 + M_z/d), P_L2 = f·(W_y·K' − W_x/2 − M_z/d)",
            "f = 1.5 and W = w·a for uniform load, f = 1.0 for point loads",
            "M_z = −W_x·e_sy + W_y·e_sx, e_sx = m + e_w (C) or e_w (Z)",
            "K' = 0 (C), I_xy/(2·I_x) (Z)",
            "Point load: all of it for l ≤ 0.3·a, 1.4·(1 − l/a) of it for l ≤ a",
            "P_rb = 0.02·P (stud) or 0.01·P",
            "β_rb = 2·(4 − 2/n)/a·Ω·P (ASD, Ω = 2.0) or ·P/φ, φ = 0.75 (LRFD), 0.70 (LSD)",
            "P_b = max(|P_L1|, |P_L2|) + P_rb, P_anc = n_m·P_b",
        ),
        assumptions=(
            "Loads are those of the design basis: service loads for ASD, factored loads for LRFD and LSD.",
            "A positive force holds the flange against moving towards −x, that is away from the tip of flange 1.",
            "Braces have equal spacing, and the forces from uniform and point loads add up.",
            "The axial part is added to the worse flange. All members of a row push the same way.",
        ),
        limitations=(
            "Neither flange is held by deck or sheathing. With sheathing on one flange see AISI S100 I6.4.",
            "The braces also hold both flanges at the supports.",
            "The strength of the brace and its connections needs its own check.",
        ),
        sources=(s100("C2.2.1, C2.3"), s240("B3.4")),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7114", "mechanical/G-7120"),
        formula=_formula,
    )
)
