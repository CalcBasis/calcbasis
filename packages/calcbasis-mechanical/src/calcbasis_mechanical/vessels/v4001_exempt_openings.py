"""mechanical/V-4001 — openings that need no reinforcement calculation (ASME VIII-1 UG-36(c)(3), GB/T 150.3 6.1.3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-4001"

UG36 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-36(c)(3): openings not requiring "
    "reinforcement calculations",
    license_status="method_cited",
    note="In vessels not subject to rapid pressure fluctuations a single opening needs no reinforcement beyond that "
    "inherent in the construction when: a welded, brazed or flued connection has a finished opening of at "
    "most 89 mm (3.5 in) in a shell or head with a required minimum thickness of 10 mm (3/8 in) or less, or at "
    "most 60 mm (2 3/8 in) in a thicker shell or head; a threaded, studded or expanded connection has a hole "
    "of at most 60 mm; two isolated openings have centres no closer than the sum of their diameters; and in a "
    "cluster of three or more no two centres are closer than (1 + 1.5·cos θ)·(d_1 + d_2) on cylinders and "
    "cones (θ between the line of centres and the longitudinal axis) or 2.5·(d_1 + d_2) on doubly curved "
    "shells and heads. The code text was not read. On 2026-12-22 the 3.5 in limit, the condition on pressure "
    "fluctuations and the three spacing rules were found in a public engineering course (R. W. Whitesides, "
    "PDHonline M205); the fractions 3/8 in and 2 3/8 in were not legible in that copy and are restated from "
    "memory.",
)
GB150_3 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 8.1.4 (openings without additional reinforcement)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition (clause 8.1.4 and table 8-1) and restated here in our own "
    "words; the conditions and wall thicknesses implemented agree with it. No additional reinforcement is "
    "needed when the design pressure is at most 2.5 MPa, the nozzle is radial with an outside diameter of at "
    "most 89 mm, the nozzle wall is at least the tabulated minimum (3.5 mm for 25, 32 and 38 mm outside "
    "diameter; 4.0 mm for 45 and 48; 5.0 mm for 57 and 65; 6.0 mm for 76 and 89, for a corrosion allowance up "
    "to 1 mm and thicker by the excess above that), two adjacent openings have centres no closer than the sum "
    "of their diameters (measured along the surface), in a group of three or more any two centres are no "
    "closer than 2.5 times that sum, and the opening is not on a category A or B weld. Above a specified "
    "tensile strength of 540 MPa the nozzle weld should be full penetration. The 2011 edition (clause 6.1.3) "
    "was not read.",
)

CODES = ("asme_viii_1", "gb_150_3")
CONNECTIONS = ("welded", "threaded_studded_or_expanded")
GROUPS = ("isolated_pair", "cluster_of_three_or_more")
SURFACES = ("cylinder_or_cone", "head_or_sphere")
GB_WALLS = ((38.0, 3.5), (48.0, 4.0), (65.0, 5.0), (89.0, 6.0))
TOL = 1.0e-9


def diameter_limit(code: str, connection: str, shell_thickness: float | None) -> float:
    if code == "gb_150_3" or connection != "welded" or shell_thickness is None:
        return 89.0 if code == "gb_150_3" else 60.0
    return 89.0 if shell_thickness <= 10.0 + TOL else 60.0


def spacing_factor(code: str, group: str, surface: str, angle: float) -> float:
    if group == "isolated_pair":
        return 1.0
    if code == "asme_viii_1" and surface == "cylinder_or_cone":
        return 1.0 + 1.5 * math.cos(math.radians(angle))
    return 2.5


def _formula(v, ctx):
    code, d = v["code"], v["opening_diameter"]
    failures = []
    out = {}
    if code == "asme_viii_1":
        if v["connection"] == "welded" and v["shell_required_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a welded connection needs the required minimum thickness of the shell or head.",
                hint="Give shell_required_thickness (the 10 mm threshold decides between 89 mm and 60 mm).",
            )
        limit = diameter_limit(code, v["connection"], v["shell_required_thickness"])
    else:
        pressure, wall = v["design_pressure"], v["nozzle_wall_thickness"]
        if pressure is None or wall is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the GB/T 150.3 rule needs the design pressure and the nozzle wall thickness.",
                hint="Give design_pressure and nozzle_wall_thickness; opening_diameter is the nozzle outside diameter.",
            )
        limit = diameter_limit(code, "welded", None)
        if pressure > 2.5 * (1.0 + TOL):
            failures.append(f"design pressure {pressure:.2f} MPa is above 2.5 MPa")
        if d <= 89.0 + TOL:
            wall_minimum = next(t for size, t in GB_WALLS if d <= size + TOL)
            out["minimum_nozzle_wall"] = wall_minimum
            if wall < wall_minimum * (1.0 - TOL):
                failures.append(f"nozzle wall {wall:.1f} mm is below the {wall_minimum:.1f} mm minimum")
    out["diameter_limit"] = limit
    out["diameter_ratio"] = d / limit
    if d > limit * (1.0 + TOL):
        failures.append(f"opening {d:.1f} mm is larger than {limit:.0f} mm")
    neighbour, distance = v["neighbour_diameter"], v["centre_distance"]
    if (neighbour is None) != (distance is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the spacing check needs the neighbouring opening's diameter and the centre distance.",
            hint="Give both, or leave both out for a single opening.",
        )
    if neighbour is not None:
        factor = spacing_factor(code, v["grouping"], v["surface"], v["angle_to_axis"])
        spacing = factor * (d + neighbour)
        out["minimum_spacing"] = spacing
        out["spacing_ratio"] = distance / spacing
        if distance < spacing * (1.0 - TOL):
            failures.append(f"centre distance {distance:.1f} mm is below the {spacing:.1f} mm minimum")
    out["exempt"] = 0.0 if failures else 1.0
    if failures:
        ctx.warn("reinforcement_calculation_needed", "Not exempt: " + "; ".join(failures) + ".")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Openings exempt from reinforcement calculation (UG-36(c)(3), GB/T 150.3)",
        version="1.0.1",
        summary=(
            "Checks whether a small opening needs a reinforcement calculation by ASME VIII-1 UG-36(c)(3) or "
            "GB/T 150.3-2024 clause 8.1.4: size limit, nozzle wall, pressure limit and spacing to a neighbouring "
            "opening."
        ),
        keywords=(
            "exempt opening",
            "UG-36",
            "no reinforcement required",
            "small opening",
            "opening spacing",
            "免补强开孔",
            "不另行补强",
            "开孔间距",
        ),
        inputs=(
            Param("code", "ASME VIII-1 or GB/T 150.3.", kind="choice", choices=CODES),
            Param(
                "opening_diameter",
                "Finished opening diameter (ASME) or nozzle outside diameter (GB).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "connection",
                "Welded, brazed or flued connection, or threaded, studded or expanded (ASME).",
                kind="choice",
                choices=CONNECTIONS,
                default="welded",
                default_reason="most nozzles are welded",
            ),
            Param(
                "shell_required_thickness",
                "Required minimum thickness of the shell or head (ASME, welded connections).",
                unit="mm",
                symbol="t_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_pressure",
                "Design pressure (GB).",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "nozzle_wall_thickness",
                "Nozzle wall thickness (GB).",
                unit="mm",
                symbol="δ_nt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "neighbour_diameter",
                "Diameter of the neighbouring opening (optional).",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "centre_distance",
                "Distance between the two centres, along the surface (optional).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grouping",
                "Two isolated openings, or part of a cluster of three or more.",
                kind="choice",
                choices=GROUPS,
                default="isolated_pair",
                default_reason="two openings with no third one nearby",
            ),
            Param(
                "surface",
                "Cylinder or cone, or doubly curved head or sphere (ASME clusters).",
                kind="choice",
                choices=SURFACES,
                default="cylinder_or_cone",
                default_reason="most nozzle clusters are on the cylindrical shell",
            ),
            Param(
                "angle_to_axis",
                "Angle between the line of centres and the longitudinal axis (ASME clusters on cylinders).",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="openings in line along the axis, the most demanding direction",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("exempt", "1 when no reinforcement calculation is needed, 0 otherwise.", "1", "exempt"),
            Output("diameter_ratio", "Opening diameter over the limit.", "1", "d/d_lim"),
            Output("diameter_limit", "Largest exempt diameter.", "mm", "d_lim"),
            Output("minimum_spacing", "Smallest allowed centre distance.", "mm", "L_min"),
            Output("spacing_ratio", "Centre distance over the minimum.", "1", "L/L_min"),
            Output("minimum_nozzle_wall", "Minimum nozzle wall (GB).", "mm", "δ_min"),
        ),
        formulas=(
            "ASME: d_lim = 89 mm for t_r ≤ 10 mm, otherwise 60 mm; 60 mm for threaded, studded or expanded",
            "ASME: L_min = d + d_2 for a pair; (1 + 1.5·cos θ)·(d + d_2) or 2.5·(d + d_2) in a cluster",
            "GB: p ≤ 2.5 MPa, d ≤ 89 mm, L_min = d + d_2 for a pair, 2.5·(d + d_2) in a group",
        ),
        assumptions=(
            "The vessel is not subject to rapid pressure fluctuations.",
            "The opening is clear of main welds (GB) and of other discontinuities.",
        ),
        limitations=(
            "Openings that fail the check need the area-replacement calculation; this result does not size it.",
            "Nozzle neck thickness (UG-45) and attachment welds are separate checks.",
        ),
        sources=(UG36, GB150_3),
        related=("mechanical/V-4006", "mechanical/V-2002", "mechanical/V-1004"),
        formula=_formula,
    )
)
