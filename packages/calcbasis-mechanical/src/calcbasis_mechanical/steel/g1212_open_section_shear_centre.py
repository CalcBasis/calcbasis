"""mechanical/G-1212 — shear centre and warping constant of a general unbranched thin-walled open section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1212"

VLASOV = Source(
    title="Sectorial properties of thin-walled open sections (Vlasov, Thin-Walled Elastic Beams; Timoshenko & "
    "Gere, Theory of Elastic Stability; Murray, Introduction to the Theory of Thin-Walled Structures)",
    license_status="public_domain",
    note="Sectorial coordinate ω about the centroid from dω = x·dy − y·dx along the centre line; shear centre "
    "from the conditions ∫ω_s·x dA = ∫ω_s·y dA = 0; warping constant I_w = ∫ω_s² dA − (∫ω_s dA)²/A.",
)


def _product(f1: float, f2: float, g1: float, g2: float) -> float:
    """Integral of the product of two linear functions over a unit-length segment."""
    return (f1 * g1 + f2 * g2) / 3.0 + (f1 * g2 + f2 * g1) / 6.0


def sectorial_properties(nodes: list[tuple[float, float]], thicknesses: list[float]) -> dict[str, float]:
    """Thin-wall properties of a chain of straight walls: nodes on the centre line, one thickness per wall."""
    areas = [t * math.dist(a, b) for a, b, t in zip(nodes[:-1], nodes[1:], thicknesses, strict=True)]
    area = sum(areas)
    cx = sum(da * (a[0] + b[0]) / 2.0 for da, a, b in zip(areas, nodes, nodes[1:], strict=False)) / area
    cy = sum(da * (a[1] + b[1]) / 2.0 for da, a, b in zip(areas, nodes, nodes[1:], strict=False)) / area
    xs = [x - cx for x, _ in nodes]
    ys = [y - cy for _, y in nodes]
    omega = [0.0]
    for i in range(len(areas)):
        omega.append(omega[-1] + xs[i] * ys[i + 1] - xs[i + 1] * ys[i])

    def integral(f, g):
        return sum(da * _product(f[i], f[i + 1], g[i], g[i + 1]) for i, da in enumerate(areas))

    ix, iy, ixy = integral(ys, ys), integral(xs, xs), integral(xs, ys)
    sx, sy = integral(omega, xs), integral(omega, ys)
    det = ix * iy - ixy**2
    if det <= 1e-12 * max(ix, iy) ** 2:
        raise CalcError(
            "invalid_value",
            "All the walls lie on one straight line: the section has no bending stiffness about that line "
            "and no defined shear centre offset.",
            hint="Give a section whose walls are not all collinear, or use G-1210 for a single plate.",
        )
    x0 = (iy * sy - ixy * sx) / det
    y0 = (ixy * sy - ix * sx) / det
    shifted = [w - x0 * y + y0 * x for w, x, y in zip(omega, xs, ys, strict=True)]
    mean = sum(da * (shifted[i] + shifted[i + 1]) / 2.0 for i, da in enumerate(areas)) / area
    normal = [w - mean for w in shifted]
    return {
        "area": area,
        "cx": cx,
        "cy": cy,
        "ix": ix,
        "iy": iy,
        "ixy": ixy,
        "x0": x0,
        "y0": y0,
        "iw": integral(normal, normal),
        "it": sum(da * t**2 / 3.0 for da, t in zip(areas, thicknesses, strict=True)),
        "omega_max": max(abs(w) for w in normal),
    }


def _formula(v, ctx):
    rows = v["points"]
    if not 3 <= len(rows) <= 40:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} point(s) given; {CALC_ID} takes 3 to 40 points along the centre line.",
            hint="Give the ends and every corner of the centre line, at least three points.",
        )
    nodes = [(row["x"], row["y"]) for row in rows]
    thicknesses = [row["thickness"] for row in rows[1:]]
    for i, t in enumerate(thicknesses, start=2):
        if t <= 0.0:
            raise CalcError(
                "invalid_value",
                f"Point {i} has thickness {t:g} mm; the wall ending at each point after the first needs a "
                "positive thickness.",
                hint="Give the thickness of the wall that runs from the previous point to this one.",
            )
        if math.dist(nodes[i - 2], nodes[i - 1]) <= 1e-9:
            raise CalcError(
                "invalid_value",
                f"Points {i - 1} and {i} coincide.",
                hint="Remove the repeated point.",
            )
    p = sectorial_properties(nodes, thicknesses)
    extent = max(max(abs(x - p["cx"]), abs(y - p["cy"])) for x, y in nodes)

    def clean(value: float, scale: float) -> float:
        """Rounding noise of a quantity that is zero by symmetry is reported as zero."""
        return 0.0 if abs(value) < 1e-9 * scale else value

    p["x0"], p["y0"] = clean(p["x0"], extent), clean(p["y0"], extent)
    p["ixy"] = clean(p["ixy"], max(p["ix"], p["iy"]))
    p["iw"] = clean(p["iw"], p["area"] * extent**4)
    p["omega_max"] = clean(p["omega_max"], extent**2)
    r0_sq = p["x0"] ** 2 + p["y0"] ** 2 + (p["ix"] + p["iy"]) / p["area"]
    shortest = min(math.dist(a, b) for a, b in zip(nodes, nodes[1:], strict=False))
    if max(thicknesses) > shortest / 2.0:
        ctx.warn(
            "thick_wall",
            "A wall is thicker than half the length of the shortest wall. Thin-wall theory is approximate here.",
        )
    return {
        "shear_centre_x": clean(p["cx"] + p["x0"], extent),
        "shear_centre_y": clean(p["cy"] + p["y0"], extent),
        "shear_centre_x0": p["x0"],
        "shear_centre_y0": p["y0"],
        "warping_constant": p["iw"],
        "torsion_constant": p["it"],
        "polar_radius_shear_centre": math.sqrt(r0_sq),
        "area": p["area"],
        "centroid_x": clean(p["cx"], extent),
        "centroid_y": clean(p["cy"], extent),
        "moment_of_inertia_x": p["ix"],
        "moment_of_inertia_y": p["iy"],
        "product_of_inertia": p["ixy"],
        "max_sectorial_coordinate": p["omega_max"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear centre and warping constant of a thin-walled open section",
        version="1.0.0",
        summary=(
            "Shear centre, warping constant and St Venant torsion constant of any thin-walled open section "
            "whose centre line is a single chain of straight walls: channels, lipped channels, Z and lipped "
            "Z sections, angles, hats and sigma profiles. The points of the centre line are given in order "
            "with the thickness of each wall. Also returns the centroid, second moments, the polar radius "
            "of gyration about the shear centre and the largest normalised sectorial coordinate."
        ),
        keywords=(
            "shear centre",
            "shear center of open section",
            "sectorial coordinate",
            "warping constant lipped channel",
            "cold-formed section properties",
            "thin-walled open section",
            "剪心",
            "剪切中心",
            "弯曲中心",
            "扇性坐标",
            "卷边槽钢",
            "开口薄壁截面",
            "冷弯薄壁型钢截面特性",
        ),
        inputs=(
            Param(
                "points",
                "Points of the wall centre line in order from one free edge to the other: both ends and every "
                "corner. The thickness on each row is that of the wall from the previous point to this one; "
                "it is not used on the first row (enter 0 there).",
                kind="table",
                fields=(
                    Param("x", "Horizontal coordinate, from any datum.", unit="mm"),
                    Param("y", "Vertical coordinate, from any datum.", unit="mm"),
                    Param("thickness", "Thickness of the wall ending at this point.", unit="mm", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output(
                "shear_centre_x", "Horizontal coordinate of the shear centre, same datum as the points.", "mm", "x_s"
            ),
            Output("shear_centre_y", "Vertical coordinate of the shear centre, same datum as the points.", "mm", "y_s"),
            Output("shear_centre_x0", "Shear centre x coordinate measured from the centroid.", "mm", "x_0"),
            Output("shear_centre_y0", "Shear centre y coordinate measured from the centroid.", "mm", "y_0"),
            Output("warping_constant", "Warping constant.", "mm**6", "I_w"),
            Output("torsion_constant", "St Venant torsion constant, Σ l·t³/3.", "mm**4", "I_t"),
            Output("polar_radius_shear_centre", "Polar radius of gyration about the shear centre.", "mm", "r_0"),
            Output("area", "Cross-sectional area.", "mm**2", "A"),
            Output("centroid_x", "Horizontal coordinate of the centroid.", "mm", "x_c"),
            Output("centroid_y", "Vertical coordinate of the centroid.", "mm", "y_c"),
            Output("moment_of_inertia_x", "Second moment of area about the centroidal x axis.", "mm**4", "I_x"),
            Output("moment_of_inertia_y", "Second moment of area about the centroidal y axis.", "mm**4", "I_y"),
            Output("product_of_inertia", "Product of inertia about the centroidal axes.", "mm**4", "I_xy"),
            Output(
                "max_sectorial_coordinate",
                "Largest normalised sectorial coordinate, for warping stresses.",
                "mm**2",
                "ω_max",
            ),
        ),
        formulas=(
            "ω_{i+1} = ω_i + x_i·y_{i+1} − x_{i+1}·y_i",
            "x_0 = (I_y·I_ωy − I_xy·I_ωx)/(I_x·I_y − I_xy²)",
            "y_0 = (I_xy·I_ωy − I_x·I_ωx)/(I_x·I_y − I_xy²)",
            "ω_s = ω − x_0·y + y_0·x − ω_mean",
            "I_w = ∫ω_s² dA",
            "r_0² = x_0² + y_0² + (I_x + I_y)/A",
        ),
        assumptions=(
            "The walls are thin and straight, and the section is a single open chain with no branches and no "
            "closed cell.",
            "x and y in the formulas are measured from the centroid; I_ωx = ∫ω·x dA and I_ωy = ∫ω·y dA.",
            "Second moments are those of the centre line with its thickness: the t³ terms of each wall about "
            "its own centre line are left out, as usual in thin-wall theory.",
        ),
        limitations=(
            "Branched sections (I, tee, sections with a wall joining at mid-length of another) are not "
            "covered; for I sections and tees use G-1211, G-1213 and G-1205.",
            "Rounded corners are entered as sharp corners or as a few short straight walls.",
        ),
        sources=(VLASOV,),
        related=("mechanical/G-1211", "mechanical/G-1204", "mechanical/G-1210", "mechanical/G-1214"),
        formula=_formula,
    )
)
