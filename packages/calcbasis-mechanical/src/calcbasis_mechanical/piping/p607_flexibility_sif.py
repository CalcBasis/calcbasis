"""mechanical/P-607 — flexibility factor and stress intensification factors of bends, mitres and tees."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p603_pressure_stresses import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-607"

COMPONENTS = (
    "elbow_or_bend",
    "mitre_bend_closely_spaced",
    "mitre_bend_widely_spaced",
    "welding_tee",
    "reinforced_fabricated_tee",
    "unreinforced_fabricated_tee",
    "extruded_welding_tee",
    "integrally_reinforced_branch_fitting",
)

FLANGED = {"none": 0, "one": 1, "both": 2}

B313_APP_D = Source(
    title="ASME B31.3, Process Piping, Appendix D, flexibility and stress intensification factors (editions "
    "before the reference to ASME B31J)",
    license_status="method_cited",
    note="Flexibility characteristic h from the component geometry, then k = 1.65/h, i_o = 0.75/h^(2/3), "
    "i_i = 0.9/h^(2/3) for elbows and bends; k = 1.52/h^(5/6) and i = 0.9/h^(2/3) for mitre bends; k = 1, "
    "i_o = 0.9/h^(2/3), i_i = 0.75·i_o + 0.25 for tees and branch connections. Factors are not less than 1. "
    "Formulas restated from general knowledge of the appendix, not read against the document; later editions "
    "refer to ASME B31J, whose factors differ.",
)


def _need(v, names, component):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: component '{component}' needs {', '.join(names)}; missing: {', '.join(missing)}.",
            hint="See the description of each input for which component uses it.",
        )


def _formula(v, ctx):
    component, od, wall = v["component"], v["outside_diameter"], v["nominal_thickness"]
    if 2.0 * wall >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall ({2 * wall:g} mm) is not smaller than the "
            f"outside diameter ({od:g} mm). No result is returned.",
            hint="Check the wall thickness and its unit.",
        )
    r2 = (od - wall) / 2.0  # mean radius of the matching pipe
    bend = component in ("elbow_or_bend", "mitre_bend_closely_spaced", "mitre_bend_widely_spaced")
    if component == "elbow_or_bend":
        _need(v, ("bend_radius",), component)
        h = wall * v["bend_radius"] / r2**2
        k, i_out, i_in = 1.65 / h, 0.75 / h ** (2.0 / 3.0), 0.9 / h ** (2.0 / 3.0)
    elif bend:
        _need(v, ("mitre_half_angle",), component)
        theta = math.radians(v["mitre_half_angle"])
        if component == "mitre_bend_closely_spaced":
            _need(v, ("mitre_spacing",), component)
            spacing = v["mitre_spacing"]
            if spacing >= r2 * (1.0 + math.tan(theta)):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID} does not apply to these inputs: a mitre spacing of {spacing:g} mm is not below "
                    f"r_2·(1 + tan θ) = {r2 * (1.0 + math.tan(theta)):.1f} mm, so the bend is widely spaced. No "
                    "result is returned.",
                    hint="Use component mitre_bend_widely_spaced.",
                )
            h = wall * spacing / (2.0 * r2**2 * math.tan(theta))
        else:
            h = wall / r2 * (1.0 + 1.0 / math.tan(theta)) / 2.0
        k = 1.52 / h ** (5.0 / 6.0)
        i_out = i_in = 0.9 / h ** (2.0 / 3.0)
    else:
        if component == "welding_tee":
            h = 3.1 * wall / r2
        elif component == "reinforced_fabricated_tee":
            _need(v, ("pad_thickness",), component)
            h = (wall + 0.5 * v["pad_thickness"]) ** 2.5 / (wall**1.5 * r2)
        elif component == "unreinforced_fabricated_tee":
            h = wall / r2
        elif component == "extruded_welding_tee":
            _need(v, ("crotch_radius",), component)
            h = (1.0 + v["crotch_radius"] / r2) * wall / r2
        else:
            h = 3.3 * wall / r2
        k = 1.0
        i_out = 0.9 / h ** (2.0 / 3.0)
        i_in = i_out if component == "integrally_reinforced_branch_fitting" else 0.75 * i_out + 0.25
    flanges = FLANGED[v["flanged_ends"]]
    if flanges and not bend:
        ctx.warn("flanges_ignored", "The flanged-end correction applies to bends only and was not used.")
    elif flanges:
        correction = h ** (flanges / 6.0)
        if correction < 1.0:
            k, i_out, i_in = k * correction, i_out * correction, i_in * correction
    return {
        "flexibility_characteristic": h,
        "flexibility_factor": max(k, 1.0),
        "in_plane_sif": max(i_in, 1.0),
        "out_plane_sif": max(i_out, 1.0),
        "mean_radius": r2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flexibility factor and stress intensification factors (B31.3 Appendix D)",
        version="1.0.0",
        summary=(
            "Flexibility characteristic h, flexibility factor k and in-plane and out-of-plane stress "
            "intensification factors of elbows and bends, mitre bends, welding tees, fabricated tees with and "
            "without reinforcing pad, extruded tees and integrally reinforced branch fittings, by the "
            "Appendix D formulas of ASME B31.3."
        ),
        keywords=(
            "stress intensification factor",
            "SIF elbow tee",
            "flexibility factor",
            "flexibility characteristic h",
            "B31.3 Appendix D",
            "应力增大系数",
            "柔性系数",
            "弯头三通 SIF",
        ),
        inputs=(
            Param("component", "Type of component.", kind="choice", choices=COMPONENTS),
            OUTSIDE_DIAMETER,
            Param(
                "nominal_thickness",
                "Nominal wall thickness of the matching pipe (for tees, of the run pipe); for elbows the "
                "thickness of the fitting.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_radius",
                "Bend radius of the elbow or bend, to the centreline (1.5 × nominal size for a long radius "
                "elbow). Needed for elbow_or_bend.",
                unit="mm",
                symbol="R_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mitre_half_angle",
                "Half of the angle between adjacent mitre cuts, θ. Needed for mitre bends; the formulas are for "
                "θ up to 22.5°.",
                unit="degree",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
                soft_max=22.5,
                range_reason="the mitre formulas are stated for a half angle up to 22.5°.",
            ),
            Param(
                "mitre_spacing",
                "Mitre spacing s at the centreline. Needed for mitre_bend_closely_spaced.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_thickness",
                "Thickness of the reinforcing pad or saddle. Needed for reinforced_fabricated_tee.",
                unit="mm",
                symbol="T_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "crotch_radius",
                "External crotch radius r_x of an extruded welding tee. Needed for extruded_welding_tee.",
                unit="mm",
                symbol="r_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flanged_ends",
                "How many ends of a bend are flanged: none, one or both; flanges stiffen the bend.",
                kind="choice",
                choices=tuple(FLANGED),
                default="none",
                default_reason="a bend welded into the line at both ends",
            ),
        ),
        outputs=(
            Output("in_plane_sif", "In-plane stress intensification factor.", "1", "i_i"),
            Output("out_plane_sif", "Out-of-plane stress intensification factor.", "1", "i_o"),
            Output("flexibility_factor", "Flexibility factor (1 for tees).", "1", "k"),
            Output("flexibility_characteristic", "Flexibility characteristic.", "1", "h"),
            Output("mean_radius", "Mean radius of the matching pipe.", "mm", "r_2", intermediate=True),
        ),
        formulas=(
            "r_2 = (D − T)/2",
            "elbow or bend: h = T·R_1/r_2²; k = 1.65/h; i_o = 0.75/h^(2/3); i_i = 0.9/h^(2/3)",
            "mitre, closely spaced: h = cot θ·T·s/(2·r_2²); widely spaced: h = (1 + cot θ)·T/(2·r_2); "
            "k = 1.52/h^(5/6); i = 0.9/h^(2/3)",
            "tees: h = 3.1·T/r_2 (welding tee); (T + T_r/2)^2.5/(T^1.5·r_2) (pad); T/r_2 (unreinforced); "
            "(1 + r_x/r_2)·T/r_2 (extruded); 3.3·T/r_2 (branch fitting)",
            "tees: k = 1; i_o = 0.9/h^(2/3); i_i = 0.75·i_o + 0.25",
            "flanged bends: k and i multiplied by h^(1/6) (one end) or h^(1/3) (both ends); all factors ≥ 1",
        ),
        assumptions=(
            "Geometry within the range the appendix covers (D/T up to about 100).",
            "For tees the factors apply to both run and branch ends, as in the appendix.",
        ),
        limitations=(
            "No pressure stiffening correction for large thin-walled elbows.",
            "Pad thickness above 1.5·T gives no further benefit in the appendix (h = 4·T/r_2); not capped here.",
            "Later code editions refer to ASME B31J, which gives different, usually lower, branch factors.",
            "Formulas restated from general knowledge of the appendix; confirm against the governing edition.",
        ),
        sources=(B313_APP_D,),
        related=("mechanical/P-605", "mechanical/P-606", "mechanical/P-211"),
        formula=_formula,
    )
)
