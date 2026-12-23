"""mechanical/G-7113 — section properties of steel studs and tracks from the SSMA designation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7113"
INCH = 25.4
DENSITY = 7850.0
# mils: design thickness and inside corner radius in inches
STEEL = {
    "18": (0.0188, 0.0843),
    "27": (0.0283, 0.0796),
    "30": (0.0312, 0.0781),
    "33": (0.0346, 0.0764),
    "43": (0.0451, 0.0712),
    "54": (0.0566, 0.0849),
    "68": (0.0713, 0.1069),
    "97": (0.1017, 0.1525),
    "118": (0.1242, 0.1863),
}
FLANGE = {
    "125": 1.25,
    "137": 1.375,
    "150": 1.5,
    "162": 1.625,
    "200": 2.0,
    "250": 2.5,
    "300": 3.0,
    "350": 3.5,
}
LIP = {"125": 0.188, "137": 0.375, "162": 0.5, "200": 0.625, "250": 0.625, "300": 0.625, "350": 1.0}

SSMA = Source(
    title="SSMA Product Technical Guide, July 2024",
    publisher="Steel Stud Manufacturers Association",
    url="https://ssma.com/wp-content/uploads/2024/07/24-7-SSMA-Technical-Guide.pdf",
    license_status="method_cited",
    section="product identification; steel thickness table; flange and lip table; section property notes",
    note="Read as extracted text on 2026-12-22. The dimensions behind the designation come from the guide; the "
    "properties are computed here and agree with eight printed rows for studs and tracks. The property tables are not "
    "reproduced.",
)
GEOMETRY = Source(
    title="Section properties of a thin-walled channel from its midline, own derivation",
    license_status="own_derivation",
    note="Straight parts and quarter-circle corners on the midline. The shear centre and the warping constant use the "
    "midline with sharp corners, which is what reproduces the printed tables.",
)


def _second(a: float, b: float) -> float:
    """Integral of the square of a value that runs linearly from a to b, per unit length."""
    return (a * a + a * b + b * b) / 3.0


def _rounded(h: float, b: float, c: float, r: float) -> tuple[float, float, float, float]:
    """Length, centroid from the web, and second moments of the midline with corner radius r (all per thickness)."""
    corners = 2 if c == 0.0 else 4
    arc, offset = math.pi * r / 2.0, r * (1.0 - 2.0 / math.pi)
    own = r**3 * (math.pi / 4.0 - 2.0 / math.pi)
    flat = b - r * (corners / 2)
    web = h - 2.0 * r
    parts = [(web, 0.0, 0.0, web**3 / 12.0, 0.0)]  # length, x, y, own about x, own about y
    for sign in (1.0, -1.0):
        parts.append((flat, r + flat / 2.0, sign * h / 2.0, 0.0, flat**3 / 12.0))
        parts.append((arc, offset, sign * (h / 2.0 - offset), own, own))
        if corners == 4:
            lip = c - r
            parts.append((arc, b - offset, sign * (h / 2.0 - offset), own, own))
            parts.append((lip, b, sign * (h / 2.0 - r - lip / 2.0), lip**3 / 12.0, 0.0))
    length = sum(p[0] for p in parts)
    xc = sum(p[0] * p[1] for p in parts) / length
    ix = sum(p[3] + p[0] * p[2] ** 2 for p in parts)
    iy = sum(p[4] + p[0] * (p[1] - xc) ** 2 for p in parts)
    return length, xc, ix, iy


def _torsion(h: float, b: float, c: float) -> tuple[float, float]:
    """Shear centre behind the web and warping constant per thickness, midline with sharp corners."""
    points = [(b, h / 2 - c), (b, h / 2), (0.0, h / 2), (0.0, -h / 2), (b, -h / 2), (b, c - h / 2)]
    segments = [(p, q, math.dist(p, q)) for p, q in zip(points, points[1:], strict=False) if p != q]

    def sectorial(pole):
        values, w = [], 0.0
        for p, q, _ in segments:
            step = (p[0] - pole) * q[1] - p[1] * (q[0] - pole)
            values.append((w, w + step))
            w += step
        total = sum(s[2] for s in segments)
        mean = sum((a + z) / 2.0 * s[2] for (a, z), s in zip(values, segments, strict=True)) / total
        return [(a - mean, z - mean) for a, z in values]

    ix = sum(_second(p[1], q[1]) * n for p, q, n in segments)
    product = sum(
        (2.0 * a * p[1] + 2.0 * z * q[1] + a * q[1] + z * p[1]) / 6.0 * n
        for (a, z), (p, q, n) in zip(sectorial(0.0), segments, strict=True)
    )
    pole = -abs(product / ix)
    cw = sum(_second(a, z) * s[2] for (a, z), s in zip(sectorial(pole), segments, strict=True))
    return -pole, cw


def _formula(v, ctx):
    t, r = (x * INCH for x in STEEL[v["thickness_mils"]])
    code, stud = v["flange_code"], v["style"] == "S"
    if stud and code not in LIP:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: studs are not made with flange {code}.",
            hint=f"Choose one of {', '.join(LIP)} for a stud, or style T for a track.",
        )
    web, flange = v["web_code"] / 100.0 * INCH, FLANGE[code] * INCH
    # web codes are cut to whole hundredths: 362 is 3-5/8 in, 137 is 1-3/8 in
    eighths = round(v["web_code"] / 100.0 * 8.0) / 8.0
    if abs(eighths * 100.0 - v["web_code"]) < 0.6:
        web = eighths * INCH
    lip = LIP[code] * INCH if stud else 0.0
    depth = web if stud else web + 2.0 * t + r
    flat_web = depth - 2.0 * (t + r)
    h, b, c, rm = depth - t, flange - t if stud else flange - t / 2.0, max(lip - t / 2.0, 0.0), r + t / 2.0
    if flat_web <= 0.0 or b <= 2.0 * rm or (stud and c <= rm):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corners do not fit into this shape.",
            hint="Use a deeper web, a wider flange or thinner steel.",
        )
    ratio = flat_web / t
    if ratio > 260.0:
        ctx.warn("web_too_slender", "The flat web is more than 260 times the thickness; SSMA lists no properties.")
    elif ratio > 200.0:
        ctx.warn(
            "web_stiffeners", "The flat web is more than 200 times the thickness: stiffen it at supports and loads."
        )
    length, xc, ix, iy = _rounded(h, b, c, rm)
    m, cw = _torsion(h, b, c)
    area = length * t
    rx, ry, xo = math.sqrt(ix / length), math.sqrt(iy / length), xc + m
    ro = math.sqrt(rx**2 + ry**2 + xo**2)
    return {
        "area": area,
        "mass_per_length": area * DENSITY / 1e6,
        "inertia_x": ix * t,
        "modulus_x": ix * t / (depth / 2.0),
        "radius_x": rx,
        "inertia_y": iy * t,
        "radius_y": ry,
        "torsion_constant": area * t**2 / 3.0,
        "warping_constant": cw * t,
        "shear_centre_to_centroid": xo,
        "polar_radius": ro,
        "beta": 1.0 - (xo / ro) ** 2,
        "depth": depth,
        "flange_width": flange,
        "lip_length": lip,
        "design_thickness": t,
        "inside_radius": r,
        "web_ratio": ratio,
        "shear_centre_to_web": m,
        "centroid_to_web": xc,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steel stud and track section properties from the SSMA designation (600S162-54)",
        version="1.0.0",
        summary=(
            "Gross section properties of cold-formed steel studs, joists and tracks from the SSMA designation, such as "
            "600S162-54: size, mass, inertia, radii of gyration, torsion and warping constants and shear centre."
        ),
        keywords=(
            "SSMA stud section properties",
            "600S162-54 properties",
            "steel stud designation",
            "cold-formed steel track properties",
            "light gauge framing section table",
            "lipped channel warping constant",
            "mils design thickness steel stud",
            "轻钢龙骨 截面特性",
            "美标 冷弯 龙骨 SSMA 600S162",
        ),
        inputs=(
            Param(
                "web_code",
                "First number of the designation, the web depth in 1/100 in: 600 is 6 in, 362 is 3-5/8 in. For a track it "
                "is the depth of the stud that fits into it.",
                symbol="d",
                hard_min=150.0,
                hard_max=1600.0,
            ),
            Param(
                "style",
                "Letter of the designation. S: stud or joist with lips. T: track without lips.",
                kind="choice",
                choices=("S", "T"),
            ),
            Param(
                "flange_code",
                "Flange width in 1/100 in: 162 is 1-5/8 in. The lip follows from it.",
                kind="choice",
                choices=tuple(FLANGE),
            ),
            Param(
                "thickness_mils",
                "Last number of the designation, the least steel thickness in 1/1000 in.",
                kind="choice",
                choices=tuple(STEEL),
            ),
        ),
        outputs=(
            Output("area", "Gross area.", "mm^2", "A"),
            Output("mass_per_length", "Mass of the steel without coating, 7850 kg/m³.", "kg/m", "g"),
            Output("inertia_x", "Second moment of area about the axis of symmetry.", "mm^4", "I_x"),
            Output("modulus_x", "Section modulus about the axis of symmetry.", "mm^3", "S_x"),
            Output("radius_x", "Radius of gyration about x.", "mm", "r_x"),
            Output("inertia_y", "Second moment of area about the weak axis.", "mm^4", "I_y"),
            Output("radius_y", "Radius of gyration about y.", "mm", "r_y"),
            Output("torsion_constant", "St. Venant torsion constant.", "mm^4", "J"),
            Output("warping_constant", "Warping constant.", "mm^6", "C_w"),
            Output("shear_centre_to_centroid", "Distance from the shear centre to the centroid.", "mm", "x_o"),
            Output("polar_radius", "Polar radius of gyration about the shear centre.", "mm", "r_o"),
            Output("beta", "Torsional-flexural constant.", "1", "β"),
            Output("depth", "Outside depth.", "mm", "D"),
            Output("flange_width", "Outside flange width.", "mm", "B"),
            Output("lip_length", "Outside lip length, zero for a track.", "mm", "C"),
            Output("design_thickness", "Design thickness without coating.", "mm", "t"),
            Output("inside_radius", "Inside corner radius.", "mm", "R", intermediate=True),
            Output("web_ratio", "Flat web over thickness.", "1", "h/t", intermediate=True),
            Output(
                "shear_centre_to_web",
                "Distance from the shear centre to the web midline.",
                "mm",
                "m",
                intermediate=True,
            ),
            Output("centroid_to_web", "Distance from the centroid to the web midline.", "mm", "x_c", intermediate=True),
        ),
        formulas=(
            "D = d (stud); D = d + 2·t + R (track)",
            "A = t·L",
            "I_x = t·∫y² ds, I_y = t·∫(x − x_c)² ds",
            "J = A·t²/3",
            "C_w = t·∫ω² ds",
            "x_o = x_c + m",
            "r_o = √(r_x² + r_y² + x_o²), β = 1 − (x_o/r_o)²",
        ),
        assumptions=(
            "L is the length of the midline, s runs along it, and ω is the sectorial coordinate about the shear centre "
            "with zero mean.",
            "Shear centre and warping constant use sharp corners on the midline, as the SSMA tables do.",
            "x_o is given as a positive distance. The SSMA tables print it with a minus sign.",
        ),
        limitations=(
            "Gross properties only. Effective properties and allowable moments depend on the yield stress.",
            "Punched holes in the web are not deducted.",
            "Furring channels, U channels and proprietary shapes are not covered.",
        ),
        sources=(SSMA, GEOMETRY),
        related=("mechanical/G-7105", "mechanical/G-7106", "mechanical/G-7103", "mechanical/G-7204"),
        formula=_formula,
    )
)
