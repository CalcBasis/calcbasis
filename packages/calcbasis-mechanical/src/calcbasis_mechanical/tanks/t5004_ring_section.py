"""mechanical/T-5004 — section modulus of a stiffening ring with its strip of tank shell."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-5004"
DETAILS = ("top_angle", "curb_angle", "one_angle", "two_angles", "formed_plate")


def _strips(detail: str, v: dict) -> tuple[list[tuple[float, float, float]], float, float]:
    """Rectangles (distance from the inside of the shell, radial width, height), shell height and radial reach."""
    t, leg, down, plate = v["shell_thickness"], v["ring_width"], v["ring_depth"], v["ring_thickness"]
    if detail == "top_angle":
        # The angle stands on the shell; its vertical leg takes up part of the 16·t.
        height = 16.0 * t - down
        parts = [(max(plate - t, 0.0), t, height), (max(t - plate, 0.0), plate, down)]
        parts.append((parts[1][0] + plate, leg - plate, plate))
        return parts, height, max(t, plate) + leg - plate
    if detail == "curb_angle":
        height = 16.0 * t + 25.0 + plate
    elif detail == "one_angle":
        height = 32.0 * t + plate
    elif detail == "two_angles":
        height = 32.0 * t + down
        # Two angles, toes of the horizontal legs butt-welded: the inner leg lies on the shell, the outer one hangs free.
        reach = 2.0 * leg
        return (
            [
                (0.0, t, height),
                (t, plate, down),
                (t + plate, reach - 2.0 * plate, plate),
                (t + reach - plate, plate, down),
            ],
            height,
            t + reach,
        )
    else:
        height = 32.0 * t + plate
        web, lip = 150.0 + 2.0 * plate, 65.0
        return (
            [
                (0.0, t, height),
                (t, leg - plate, plate),
                (t + leg - plate, plate, web),
                (t + leg - lip, lip - plate, plate),
            ],
            height,
            t + leg,
        )
    return [(0.0, t, height), (t, leg - plate, plate), (t + leg - plate, plate, down)], height, t + leg


def _formula(v, ctx):
    detail = v["detail"]
    plate = v["ring_thickness"]
    if detail == "formed_plate":
        if v["ring_width"] <= 65.0 + plate:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a formed plate has to be wider than its lip of 65 mm.",
                hint="Usual widths are 250 mm to 1000 mm.",
            )
    elif v["ring_depth"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an angle needs ring_depth.",
            hint="Give the vertical leg of the angle. Put the longer leg horizontally.",
        )
    elif min(v["ring_width"], v["ring_depth"]) <= plate:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the legs of the angle have to be longer than its thickness.",
            hint="For 100 × 75 × 8 give ring_width 100 mm, ring_depth 75 mm and ring_thickness 8 mm.",
        )
    if detail == "top_angle" and v["ring_depth"] >= 16.0 * v["shell_thickness"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vertical leg is longer than the 16·t that counts at the top of the shell.",
            hint="Use a smaller angle or a curb angle.",
        )
    parts, height, reach = _strips(detail, v)
    area = math.fsum(b * h for _, b, h in parts)
    centroid = math.fsum(b * h * (x + b / 2.0) for x, b, h in parts) / area
    inertia = math.fsum(h * b**3 / 12.0 + b * h * (x + b / 2.0 - centroid) ** 2 for x, b, h in parts)
    far = max(reach - centroid, centroid)
    modulus = inertia / far / 1000.0
    result = {
        "section_modulus": modulus,
        "inertia": inertia / 1e4,
        "area": area,
        "centroid": centroid,
        "shell_height": height,
        "ring_reach": reach,
        "ring_area": area - v["shell_thickness"] * height,
    }
    if v["required_modulus"] is not None:
        result["utilization"] = 100.0 * v["required_modulus"] / modulus
        if v["required_modulus"] > modulus * (1.0 + 1e-9):
            ctx.warn("ring_too_small", f"The ring has {modulus:.4g} cm³ and needs {v['required_modulus']:.4g} cm³.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind girder section modulus with tank shell",
        version="1.0.0",
        summary=(
            "Section modulus, inertia and area of a wind girder or top angle together with the strip of tank shell that works with "
            "it, for the five ring sections of API 650."
        ),
        keywords=(
            "stiffening ring section modulus",
            "wind girder properties",
            "top angle section modulus",
            "curb angle tank",
            "Figure 5-24 Table 5-20",
            "抗风圈截面模量",
            "加强圈组合截面",
            "包边角钢截面系数",
            "抗风圈截面性质",
        ),
        inputs=(
            Param("detail", "Section of the ring: details a to e of Figure 5-24.", kind="choice", choices=DETAILS),
            positive("shell_thickness", "Thickness of the shell at the ring.", "mm", "t"),
            positive("ring_width", "Horizontal leg of one angle, or width of the formed plate.", "mm", "b"),
            positive("ring_depth", "Vertical leg of the angle.", "mm", "h", required=False),
            positive("ring_thickness", "Thickness of the angle or formed plate.", "mm", "t_r"),
            positive(
                "required_modulus",
                "Section modulus needed, from mechanical/T-5001 or T-5002.",
                "cm**3",
                "Z_req",
                required=False,
            ),
        ),
        outputs=(
            Output("section_modulus", "Smallest section modulus of ring and shell strip.", "cm**3", "Z"),
            Output("inertia", "Moment of inertia about the vertical axis.", "cm**4", "I"),
            Output("area", "Area of ring and shell strip.", "mm**2", "A"),
            Output("ring_area", "Area of the ring alone.", "mm**2", "A_r"),
            Output("centroid", "Centroid from the inside of the shell.", "mm", "x_c"),
            Output("shell_height", "Height of the shell strip.", "mm", "h_s"),
            Output("ring_reach", "Outside of the ring from the inside of the shell.", "mm", "x_o"),
            Output("utilization", "Needed over existing section modulus.", "percent", "η"),
        ),
        formulas=(
            "h_s = 16·t − h (top angle), 16·t + 25 mm + t_r (curb angle), 32·t + t_r (one angle, formed plate), 32·t + h (two angles)",
            "A = Σ A_i, x_c = Σ A_i·x_i/A",
            "I = Σ [h_i·b_i³/12 + A_i·(x_i − x_c)²]",
            "Z = I/max(x_c, x_o − x_c)",
            "x_o = t + b, for two angles t + 2·b, for a top angle max(t, t_r) + b − t_r",
            "η = Z_req/Z",
        ),
        assumptions=(
            "Plates and legs are rectangles without root radius; for two angles the horizontal legs meet end to end.",
            "A formed plate has a lip of 65 mm and 150 mm clear height, as in detail e.",
            "A top angle and the shell are flush on their outside.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The standard counts the shell thickness as built. In the corroded state the section is smaller.",
            "Openings for ladders and joints of the ring have to keep the same section modulus.",
        ),
        sources=(
            api650(
                "5.9.6.2, Figure 5-24 and Table 5-20a",
                "Sections and height of shell that counts. The section moduli here agree with the table to its last digit or two.",
            ),
        ),
        related=("mechanical/T-5001", "mechanical/T-5002", "mechanical/V-3201"),
        formula=_formula,
    )
)
