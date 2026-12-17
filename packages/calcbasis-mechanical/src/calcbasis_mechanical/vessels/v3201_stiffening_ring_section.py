"""mechanical/V-3201 — section properties of a stiffening ring combined with the effective width of shell."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-3201"

GEOMETRY = Source(
    title="Parallel-axis theorem for the composite section of a stiffening ring and a strip of shell",
    license_status="public_domain",
    note="Area, centroid and second moment of area of two parts about their common neutral axis parallel to "
    "the shell surface: I = I_r + A_r·(e − ȳ)² + I_s + A_s·ȳ², with ȳ = A_r·e/(A_r + A_s) measured from the "
    "mid-surface of the shell. In every text on strength of materials.",
)
EFFECTIVE_WIDTH = Source(
    title="Width of shell acting with a stiffening ring: ASME BPVC Section VIII Division 1, UG-29 (definition of "
    "the combined moment of inertia); GB/T 150.3, external pressure stiffening rings",
    license_status="method_cited",
    note="ASME takes a width of shell of not more than 1.10·√(D_o·t_s) as acting with the ring, half on each "
    "side of the ring centroid, with no overlap between neighbouring rings; GB/T 150.3 uses 0.55·√(D_o·δ_e) on "
    "each side, which is the same width. The expression 1.10·√(D_o·t_s) with the nominal (corroded) shell "
    "thickness was confirmed on 2026-12-17 in a public engineering forum thread quoting UG-29 (eng-tips.com, "
    "thread 426123); the half-each-side and no-overlap conditions and the GB/T 150 form are restated from "
    "memory. Neither code was read.",
    url="https://eng-tips.com/threads/calculating-the-combined-ring-shell-section-i.426123",
)


def _formula(v, ctx):
    d_o, t = v["shell_outside_diameter"], v["shell_thickness"]
    if 2.0 * t >= d_o:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a wall of {t:g} mm does not fit a shell of {d_o:g} mm outside diameter.",
            hint="shell_thickness is one wall.",
        )
    bar = (v["ring_height"], v["ring_thickness"])
    section = (v["ring_area"], v["ring_moment_of_inertia"], v["ring_centroid_distance"])
    has_bar = all(x is not None for x in bar)
    has_section = all(x is not None for x in section)
    partial = (any(x is not None for x in bar) and not has_bar) or (
        any(x is not None for x in section) and not has_section
    )
    if partial or has_bar == has_section:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: describe the ring either as a flat bar (ring_height and ring_thickness) or as a "
            "section (ring_area, ring_moment_of_inertia and ring_centroid_distance), not both and not in part.",
            hint="For an angle, tee or channel take the three section values from a section table.",
        )
    if has_bar:
        height, width = bar
        area, inertia, arm = height * width, width * height**3 / 12.0, height / 2.0
    else:
        area, inertia, arm = section
    limit = 1.10 * math.sqrt(d_o * t)
    width_eff = limit
    if v["effective_width"] is not None:
        width_eff = v["effective_width"]
        if width_eff > limit * (1.0 + 1e-9):
            ctx.warn(
                "width_above_code_limit",
                f"The effective width of {width_eff:.4g} mm is more than 1.10·√(D_o·t) = {limit:.4g} mm, the "
                "most that ASME VIII-1 and GB/T 150 allow to act with the ring.",
            )
    spacing = v["ring_spacing"]
    if spacing is not None and width_eff > spacing:
        width_eff = spacing
        ctx.warn(
            "width_limited_by_spacing",
            f"The rings are {spacing:.4g} mm apart, less than the effective width; the shell strip is "
            "limited to the spacing so that neighbouring strips do not overlap.",
        )
    shell_area = width_eff * t
    shell_inertia = width_eff * t**3 / 12.0
    lever = arm + t / 2.0  # ring centroid from the shell mid-surface
    total = area + shell_area
    y_bar = area * lever / total
    combined = inertia + area * (lever - y_bar) ** 2 + shell_inertia + shell_area * y_bar**2
    return {
        "combined_moment_of_inertia": combined,
        "ring_moment_of_inertia_result": inertia,
        "combined_area": total,
        "neutral_axis_offset": y_bar,
        "effective_width_used": width_eff,
        "ring_area_used": area,
        "ring_centroid_from_midsurface": lever,
        "inertia_ratio": combined / inertia,
    }


def _mm(name: str, text: str, symbol: str, unit: str = "mm") -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Stiffening ring section properties with the effective width of shell",
        version="1.0.0",
        summary=(
            "Area, neutral axis and second moment of area of a stiffening ring acting together with the "
            "effective width of shell, 1.10·√(D_o·t), for a flat-bar ring or any section given by its area, "
            "moment of inertia and centroid."
        ),
        keywords=(
            "stiffening ring",
            "combined moment of inertia",
            "effective shell width",
            "ring shell section",
            "vacuum ring",
            "external pressure stiffener",
            "加强圈",
            "组合截面惯性矩",
            "壳体有效宽度",
            "外压加强圈",
            "组合惯性矩",
        ),
        inputs=(
            Param(
                "shell_outside_diameter",
                "Outside diameter of the shell.",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shell_thickness",
                "Shell thickness that acts with the ring (nominal less corrosion allowance).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _mm("ring_height", "Flat bar: height of the bar, measured radially from the shell surface.", "h"),
            _mm("ring_thickness", "Flat bar: thickness of the bar, measured along the shell.", "b"),
            _mm("ring_area", "Any section: cross-sectional area of the ring.", "A_r", "mm**2"),
            _mm(
                "ring_moment_of_inertia",
                "Any section: second moment of area of the ring about its own centroidal axis parallel to "
                "the shell surface.",
                "I_r",
                "mm**4",
            ),
            _mm(
                "ring_centroid_distance",
                "Any section: distance of the ring centroid from the shell surface it is attached to.",
                "c",
            ),
            _mm(
                "effective_width",
                "Width of shell acting with the ring (optional; without it 1.10·√(D_o·t) is used).",
                "L_e",
            ),
            _mm("ring_spacing", "Centre-to-centre spacing of the rings (optional; limits the width).", "L_s"),
        ),
        outputs=(
            Output(
                "combined_moment_of_inertia",
                "Second moment of area of ring and shell strip about their common neutral axis.",
                "mm**4",
                "I_c",
            ),
            Output("ring_moment_of_inertia_result", "Second moment of area of the ring alone.", "mm**4", "I_r"),
            Output("combined_area", "Area of ring and shell strip.", "mm**2", "A_c"),
            Output(
                "neutral_axis_offset",
                "Distance of the common neutral axis from the shell mid-surface, towards the ring.",
                "mm",
                "ȳ",
            ),
            Output("effective_width_used", "Width of shell taken as acting with the ring.", "mm", "L_e"),
            Output("ring_area_used", "Area of the ring.", "mm**2", "A_r", intermediate=True),
            Output(
                "ring_centroid_from_midsurface",
                "Ring centroid from the shell mid-surface.",
                "mm",
                "e",
                intermediate=True,
            ),
            Output("inertia_ratio", "Combined over ring-alone moment of inertia.", "1", "I_c/I_r", intermediate=True),
        ),
        formulas=(
            "L_e = 1.10·√(D_o·t)",
            "e = c + t/2, ȳ = A_r·e/(A_r + L_e·t)",
            "I_c = I_r + A_r·(e − ȳ)² + L_e·t³/12 + L_e·t·ȳ²",
            "A_r = b·h, I_r = b·h³/12, c = h/2   (flat bar)",
        ),
        assumptions=(
            "The ring is welded to the shell so that both bend together; the result is the same for a ring "
            "inside or outside the shell.",
            "The shell strip is treated as a flat rectangle; its curvature is neglected.",
        ),
        limitations=(
            "This gives the section properties only. Whether the ring is stiff enough for the external "
            "pressure (required moment of inertia) is a separate check by the code.",
            "EN 13445-3 uses a different effective length of shell; give it as effective_width.",
        ),
        sources=(GEOMETRY, EFFECTIVE_WIDTH),
        related=("mechanical/V-2311",),
        formula=_formula,
    )
)
