"""mechanical/R-8607 — Beam strengthened with carbon fibre strips: shear (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._strengthen import (
    OLD_CONCRETE,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
)

CALC_ID = "mechanical/R-8607"
# ψ_vb of table 10.3.3 for a shear span ratio of 1.5 and less, and of 3 and more
WRAP = {"closed": (0.68, 1.00), "u_anchored": (0.60, 0.88), "u_sheet_pressed": (0.50, 0.75)}


def _formula(v, ctx):
    b, h0, web = v["width"], v["effective_depth"], v["web_height"]
    gap, wide = v["strip_spacing"], v["strip_width"]
    if gap < wide:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: strip_spacing must not be below strip_width.",
            hint="Measure the spacing from centre to centre.",
        )
    low, high = WRAP[v["wrap"]]
    if v["load"] == "distributed":
        factor = high
    else:
        if v["shear_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: shear_ratio is needed with point loads.",
                hint="It is a/h0, the distance from the load to the support over the effective depth.",
            )
        factor = low + (high - low) * min(max((v["shear_ratio"] - 1.5) / 1.5, 0.0), 1.0)
    stress = (0.28 if v["frame_or_cantilever"] == "yes" else 0.56) * v["fibre_strength"]
    area = 2.0 * v["layers"] * wide * v["layer_thickness"]
    added = factor * stress * area * v["strip_height"] / gap / 1e3
    ratio = (h0 if web is None else web) / b
    share = 0.25 if ratio <= 4.0 else (0.20 if ratio >= 6.0 else 0.25 - 0.025 * (ratio - 4.0))
    most = share * v["old_concrete_strength"] * b * h0 / 1e3
    strength = min(v["old_strength"] + added, most)
    use = 100.0 * v["shear"] / strength
    if v["shear"] > most * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "The concrete of the web would crush. Fibre cannot help. Make the section larger."
        )
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened beam is still too weak. Add layers or put the strips closer.")
    return {
        "utilization": use,
        "strength": strength,
        "fibre_strength_added": added,
        "section_limit": most,
        "wrap_factor": factor,
        "fibre_stress": stress,
        "fibre_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with carbon fibre strips: shear (GB 50367)",
        version="1.0.0",
        summary="Shear strength that fibre strips glued around or in a U on a concrete beam add, the check of the whole beam and the largest shear force of the section, to GB 50367.",
        keywords=(
            "strengthening",
            "carbon fibre",
            "CFRP",
            "FRP",
            "U-wrap",
            "shear strength",
            "beam",
            "GB 50367",
            "碳纤维加固",
            "受剪",
            "U形箍",
            "环形箍",
            "抗剪加固",
            "纤维条带",
        ),
        inputs=(
            positive("shear", "Design shear force after the work.", "kN", "V"),
            not_negative("old_strength", "Shear strength of the old beam (mechanical/R-2101).", "kN", "V_b0"),
            positive("width", "Width of the section, for a tee section that of the web.", "mm", "b"),
            positive("effective_depth", "Effective depth.", "mm", "h_0"),
            positive(
                "web_height",
                "Clear height of the web. Left out: the effective depth, right for a rectangle.",
                "mm",
                "h_w",
                False,
            ),
            OLD_CONCRETE,
            Param(
                "wrap",
                "closed: a ring or a U that locks itself. u_anchored: a U with glued anchors or steel strips. u_sheet_pressed: a U held by a sheet strip.",
                kind="choice",
                choices=("closed", "u_anchored", "u_sheet_pressed"),
            ),
            Param(
                "load",
                "distributed load, or point loads that cause most of the shear force.",
                kind="choice",
                choices=("distributed", "point"),
                default="distributed",
                default_reason="usual floor beam",
            ),
            positive("shear_ratio", "Shear span over effective depth, for point loads.", "1", "λ", False),
            Param(
                "frame_or_cantilever",
                "The beam belongs to a frame or is a cantilever.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the safe choice",
            ),
            positive(
                "fibre_strength",
                "Design strength of the fibre from tables 4.3.4, for example 2300 MPa for sheets of high-strength carbon I in normal members and 1600 MPa in important ones.",
                "MPa",
                "f_f0",
            ),
            positive("layer_thickness", "Thickness of one layer.", "mm", "t_f"),
            Param(
                "layers",
                "Number of layers.",
                whole=True,
                unit="1",
                symbol="n_f",
                hard_min=1,
                default=1,
                default_reason="one layer",
            ),
            positive("strip_width", "Width of one strip along the beam.", "mm", "b_f"),
            positive("strip_spacing", "Spacing of the strips from centre to centre.", "mm", "s_f"),
            positive(
                "strip_height",
                "Height of the strip on the side of the beam. For a ring the depth of the beam.",
                "mm",
                "h_f",
            ),
        ),
        outputs=(
            Output("utilization", "Shear force against the strength.", "percent", "η"),
            Output("strength", "Shear strength after the work.", "kN", "V_u"),
            Output("fibre_strength_added", "Part of the fibre.", "kN", "V_bf"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("wrap_factor", "Factor for the way the strip is held.", "1", "ψ_vb"),
            Output("fibre_stress", "Strength of the fibre in shear.", "MPa", "f_f"),
            Output("fibre_area", "Area of one strip, both legs.", "mm**2", "A_f"),
        ),
        formulas=(
            "V_u = min(V_b0 + V_bf, V_max)",
            "V_bf = ψ_vb·f_f·A_f·h_f/s_f, A_f = 2·n_f·b_f·t_f",
            "f_f = 0.56·f_f0, or 0.28·f_f0 for frame beams and cantilevers",
            "V_max = k·f_c0·b·h_0, k = 0.25 for h_w/b ≤ 4, 0.20 for h_w/b ≥ 6, linear between",
            "ψ_vb from table 10.3.3, linear for λ between 1.5 and 3",
        ),
        assumptions=(
            "The strips stand at right angles to the beam.",
            "The factor for strong concrete is 1, because the old concrete is C50 at most.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "Strips on the sides alone are not allowed (10.3.1).",
            "Rounded corners, spacing and anchors follow 10.9.",
        ),
        sources=(
            gb50367(
                "10.3.1 to 10.3.3, 4.3.4, 3.2.4",
                "Shear strength of strips, factors for the way they are held and limit of the section.",
            ),
        ),
        related=(
            "mechanical/R-8606",
            "mechanical/R-2101",
            "mechanical/R-8601",
        ),
        formula=_formula,
    )
)
