"""mechanical/P-212 — wall thinning and flattening of a pipe bend made by bending straight pipe."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-212"

# Radius of bend in pipe diameters -> minimum thickness before bending as a multiple of the required thickness.
ALLOWANCE_POINTS = ((3.0, 1.25), (4.0, 1.14), (5.0, 1.08), (6.0, 1.06))
FLATTENING_LIMIT = {"internal": 8.0, "external": 3.0}

GEOMETRY = Source(
    title="Constant-volume estimate of bend thinning (general forming practice)",
    license_status="method_cited",
    note="With the neutral surface on the pipe centreline a fibre at the extrados is stretched by "
    "(R + D/2)/R and one at the intrados shortened by (R − D/2)/R, and the wall changes in inverse "
    "proportion. In a real bend the neutral surface moves toward the intrados, so the extrados thins more "
    "than this; bending shops quote about 18 % at 3D against the 14 % of the formula.",
)
B311_TABLE = Source(
    title="ASME B31.1, Power Piping, Table 102.4.5 (thickness recommended before bending)",
    license_status="method_cited",
    note="Minimum thickness before bending 1.06·t_m for a bend radius of 6 pipe diameters or more, 1.08·t_m "
    "for 5, 1.14·t_m for 4 and 1.25·t_m for 3, interpolated between. The code was not read; on 2026-12-15 the "
    "four values and the interpolation rule were checked against the reproduction of the table in the US "
    "military piping design manual (Table 5-4, 'Wall thickness for bending'). The table counts the radius in "
    "nominal pipe diameters; this calculation divides by the outside diameter, which is slightly conservative.",
    url="https://ufgscriteria.tpub.com/4_159_01/4_159_010224.htm",
)
B313_FLATTENING = Source(
    title="ASME B31.3, Process Piping, para. 332.2.1 (bend flattening); EN 13480-4 (out-of-roundness of bends)",
    license_status="method_cited",
    note="B31.3: the difference between the largest and smallest diameter at any cross-section of a bend is "
    "limited to 8 % of the nominal outside diameter for internal pressure and 3 % for external pressure. "
    "EN 13480-4 defines out-of-roundness as u = 2·(D_max − D_min)/(D_max + D_min)·100 and limits it by a "
    "figure that depends on the bend radius, which is not reproduced. Both restated from general knowledge of "
    "the codes, not read against the current editions.",
)


def allowance_factor(radius_ratio: float) -> float | None:
    """Table factor on the required thickness; None below 3 diameters, where the table gives nothing."""
    if radius_ratio < ALLOWANCE_POINTS[0][0]:
        return None
    if radius_ratio >= ALLOWANCE_POINTS[-1][0]:
        return ALLOWANCE_POINTS[-1][1]
    for (r0, f0), (r1, f1) in zip(ALLOWANCE_POINTS, ALLOWANCE_POINTS[1:], strict=False):
        if radius_ratio <= r1:
            return f0 + (f1 - f0) * (radius_ratio - r0) / (r1 - r0)
    return ALLOWANCE_POINTS[-1][1]


def _formula(v, ctx):
    od, wall, radius = v["outside_diameter"], v["wall_thickness"], v["bend_radius"]
    required = v["required_thickness"]
    d_max, d_min, loading = v["maximum_diameter"], v["minimum_diameter"], v["pressure_loading"]
    if wall >= od / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall thickness must be less than half the outside diameter.",
            hint="Check the units of wall_thickness and outside_diameter.",
        )
    if radius <= od / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a bend radius of {radius:g} mm is not more than half the "
            f"outside diameter ({od / 2:g} mm). No result is returned.",
            hint="bend_radius is measured to the pipe centreline.",
        )
    if (d_max is None) != (d_min is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: maximum_diameter and minimum_diameter are measured on the same cross-section; give both.",
            hint="Leave both out to get the thinning estimate only.",
        )
    ratio = radius / od
    stretch = (radius + od / 2.0) / radius
    extrados = wall / stretch
    out = {
        "radius_ratio": ratio,
        "extrados_thickness": extrados,
        "thinning": 100.0 * (1.0 - 1.0 / stretch),
        "intrados_thickness": wall * radius / (radius - od / 2.0),
    }
    factor = allowance_factor(ratio)
    if factor is None:
        ctx.warn(
            "tight_bend",
            f"R/D = {ratio:.2f} is below 3, where the thickness allowance table stops and the constant-volume "
            "estimate is least reliable; qualify the bending procedure by a test bend.",
        )
    if required is not None:
        out["starting_thickness_geometric"] = required * stretch
        if factor is not None:
            out["starting_thickness_recommended"] = required * factor
        if extrados < required:
            ctx.warn(
                "extrados_below_required",
                f"The estimated extrados thickness ({extrados:.2f} mm) is below the required thickness "
                f"({required:g} mm); start from a heavier wall.",
            )
        elif factor is not None and wall < required * factor:
            ctx.warn(
                "below_recommended_allowance",
                f"The wall before bending ({wall:g} mm) is below the recommended {factor:.3f} x required "
                f"thickness ({required * factor:.2f} mm); the constant-volume estimate passes, but measure the "
                "extrados after bending.",
            )
    if d_max is not None:
        if d_max < d_min:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: maximum_diameter is smaller than minimum_diameter.",
                hint="Swap the two measurements.",
            )
        flattening = 100.0 * (d_max - d_min) / od
        out["flattening"] = flattening
        out["out_of_roundness"] = 200.0 * (d_max - d_min) / (d_max + d_min)
        if loading is None:
            ctx.warn(
                "no_flattening_limit",
                "No pressure_loading given, so the flattening is not compared with a limit (8 % for internal "
                "pressure, 3 % for external pressure in ASME B31.3).",
            )
        else:
            limit = FLATTENING_LIMIT[loading]
            out["flattening_limit"] = limit
            if flattening > limit:
                ctx.warn(
                    "flattening_exceeds_limit",
                    f"Flattening of {flattening:.1f} % is above the {limit:g} % allowed for {loading} pressure.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipe bend thinning and flattening check",
        version="1.0.0",
        summary=(
            "Estimated wall thickness at the extrados and intrados of a bend formed from straight pipe, the "
            "thickness to start from so that a required thickness remains (constant-volume estimate and the "
            "ASME B31.1 allowance table), and the flattening of a measured cross-section against the ASME "
            "B31.3 limits of 8 % and 3 %."
        ),
        keywords=(
            "bend thinning",
            "pipe bending wall thinning",
            "extrados thickness",
            "bend ovality",
            "flattening limit",
            "thickness before bending",
            "弯管减薄",
            "弯管椭圆度",
            "弯制前壁厚",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Wall thickness of the straight pipe before bending (use the minimum, nominal less mill tolerance, "
                "for a check against a required thickness).",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_radius",
                "Bend radius to the pipe centreline.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "required_thickness",
                "Thickness that must remain after bending, including allowances (for example the extrados "
                "thickness from mechanical/P-211). Give it to get the thickness to start from.",
                unit="mm",
                symbol="t_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "maximum_diameter",
                "Largest outside diameter measured on a cross-section of the finished bend.",
                unit="mm",
                symbol="D_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "minimum_diameter",
                "Smallest outside diameter measured on the same cross-section.",
                unit="mm",
                symbol="D_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_loading",
                "Whether the bend is designed for internal or external pressure; sets the flattening limit. "
                "No default.",
                kind="choice",
                choices=("internal", "external"),
                required=False,
            ),
        ),
        outputs=(
            Output("radius_ratio", "Bend radius over outside diameter.", "1", intermediate=True),
            Output("extrados_thickness", "Estimated thickness at the outside of the bend.", "mm", "t_ext"),
            Output("thinning", "Estimated thinning at the extrados as a share of the starting wall.", "percent"),
            Output("intrados_thickness", "Estimated thickness at the inside of the bend.", "mm", "t_int"),
            Output(
                "starting_thickness_geometric",
                "Thickness before bending that leaves the required thickness by the constant-volume estimate.",
                "mm",
                "T_geo",
            ),
            Output(
                "starting_thickness_recommended",
                "Thickness before bending recommended by the ASME B31.1 table (bend radius of 3 diameters or more).",
                "mm",
                "T_rec",
            ),
            Output("flattening", "Difference of the measured diameters over the outside diameter.", "percent"),
            Output("out_of_roundness", "Out-of-roundness u as EN 13480-4 defines it.", "percent", "u"),
            Output("flattening_limit", "ASME B31.3 flattening limit for the pressure loading.", "percent"),
        ),
        formulas=(
            "t_ext = T·R/(R + D/2), thinning = 100·(1 − t_ext/T)",
            "t_int = T·R/(R − D/2)",
            "T_geo = t_m·(R + D/2)/R",
            "T_rec = k·t_m, k = 1.25, 1.14, 1.08, 1.06 at R/D = 3, 4, 5, 6 or more (interpolated)",
            "flattening = 100·(D_max − D_min)/D ≤ 8 % (internal pressure), 3 % (external pressure)",
            "u = 200·(D_max − D_min)/(D_max + D_min)",
        ),
        assumptions=(
            "Constant wall volume with the neutral surface on the pipe centreline; no axial boost and no "
            "mandrel effects.",
            "The flattening is measured on the worst cross-section of the finished bend.",
        ),
        limitations=(
            "The thinning is an estimate for ordering pipe. Real thinning depends on the machine, the material "
            "and hot or cold bending and is usually higher; the finished bend is accepted on measured thickness.",
            "Does not give the thickness the bend needs for pressure (mechanical/P-211) or the forming strain and "
            "heat treatment rules of the codes.",
            "Not for forged or pressed elbows, mitre bends or wrinkle bends.",
        ),
        sources=(GEOMETRY, B311_TABLE, B313_FLATTENING),
        related=("mechanical/P-211", "mechanical/P-201", "mechanical/P-213", "mechanical/P-101"),
        formula=_formula,
    )
)
