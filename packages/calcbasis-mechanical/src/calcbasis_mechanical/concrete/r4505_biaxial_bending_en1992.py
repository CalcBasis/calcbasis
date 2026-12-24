"""mechanical/R-4505 — Column bent about both axes (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CYLINDER,
    SCOPE_EN,
    check_range,
    column_shape,
    en1992,
)

CALC_ID = "mechanical/R-4505"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    round_ = v["shape"] == "circular"
    area, _ = column_shape(v, CALC_ID)
    width = v["height"] if round_ else v["width"]
    steel = v["steel_area"]
    push = (area * v["long_term_factor"] * f / 1.5 + steel * fy / 1.15) / 1e3
    use = v["axial_force"] / push
    if use > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of {push:.4g} kN.",
            hint="Use a larger section, stronger concrete or more steel.",
        )
    if round_:
        power = 2.0
    elif use <= 0.7:
        power = 1.0 + 0.5 * max(use - 0.1, 0.0) / 0.6
    else:
        power = 1.5 + 0.5 * (min(use, 1.0) - 0.7) / 0.3
    about_y, about_z = v["moment_y"] / v["strength_y"], v["moment_z"] / v["strength_z"]
    total = about_y**power + about_z**power
    result = {
        "utilization": 100.0 * total,
        "share_y": 100.0 * about_y,
        "share_z": 100.0 * about_z,
        "exponent": power,
        "axial_strength": push,
        "axial_share": 100.0 * use,
        "eccentricity_y": v["moment_z"] / v["axial_force"] * 1e3,
        "eccentricity_z": v["moment_y"] / v["axial_force"] * 1e3,
    }
    simple = False
    if v["slenderness_y"] is not None and v["slenderness_z"] is not None:
        slim = v["slenderness_y"] / v["slenderness_z"]
        along_y = result["eccentricity_y"] / v["height"]
        along_z = result["eccentricity_z"] / width
        big, small = max(along_y, along_z), min(along_y, along_z)
        result["slenderness_ratio"] = max(slim, 1.0 / slim)
        result["eccentricity_ratio"] = small / big if big > 0.0 else 0.0
        simple = result["slenderness_ratio"] <= 2.0 * (1 + 1e-9) and result["eccentricity_ratio"] <= 0.2 * (1 + 1e-9)
    elif v["slenderness_y"] is not None or v["slenderness_z"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the slenderness about both axes.",
            hint="Leave both out to skip the test of 5.8.9 (3).",
        )
    if max(about_y, about_z) > 1.0 + 1e-9:
        ctx.warn("one_axis_too_weak", "The column is too weak about one axis alone.")
    elif simple:
        ctx.warn(
            "separate_checks_enough",
            "By 5.8.9 (3) the two directions may be checked one by one here. The utilization of the combined check is then only for information.",
        )
    elif total > 1.0 + 1e-9:
        ctx.warn("too_weak", "The column does not carry both moments together.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column bent about both axes (EN 1992-1-1)",
        version="1.0.0",
        summary="Simple check of a column with axial force and moments about both axes, to EN 1992-1-1, 5.8.9.",
        keywords=(
            "biaxial bending",
            "interaction exponent",
            "column with two moments",
            "skew bending",
            "EN 1992",
            "Eurocode 2",
            "双向偏压",
            "双向压弯",
            "欧标柱验算",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            not_negative(
                "moment_y",
                "Design moment about the y-axis, with the second-order part. It bends the column in the direction of width.",
                "kN*m",
                "M_y",
            ),
            not_negative(
                "moment_z",
                "Design moment about the z-axis, with the second-order part. It bends the column in the direction of height.",
                "kN*m",
                "M_z",
            ),
            positive(
                "strength_y",
                "Moment that the section can carry about the y-axis with this axial force.",
                "kN*m",
                "M_Ry",
            ),
            positive(
                "strength_z",
                "Moment that the section can carry about the z-axis with this axial force.",
                "kN*m",
                "M_Rz",
            ),
            positive("steel_area", "Area of all long bars.", "mm**2", "A_s"),
            CYLINDER,
            BAR_STRENGTH,
            positive("slenderness_y", "Slenderness for bending about the y-axis.", "1", "λ_y", False),
            positive("slenderness_z", "Slenderness for bending about the z-axis.", "1", "λ_z", False),
            ALPHA_CC,
        ),
        outputs=(
            Output("utilization", "Sum of the two parts. Up to 100 % is safe.", "percent", "η"),
            Output("share_y", "Moment about the y-axis over its strength.", "percent", "r_y"),
            Output("share_z", "Moment about the z-axis over its strength.", "percent", "r_z"),
            Output("exponent", "Exponent.", "1", "a"),
            Output("axial_strength", "Strength for axial force alone.", "kN", "N_Rd"),
            Output("axial_share", "Axial force over this strength.", "percent", "p"),
            Output("eccentricity_y", "Eccentricity along the depth h.", "mm", "e_y"),
            Output("eccentricity_z", "Eccentricity along the width b.", "mm", "e_z"),
            Output("slenderness_ratio", "Larger slenderness over the smaller one.", "1", "r_λ"),
            Output("eccentricity_ratio", "Smaller relative eccentricity over the larger one.", "1", "r_e"),
        ),
        formulas=(
            "η = r_y^a + r_z^a ≤ 1, r_y = M_y/M_Ry, r_z = M_z/M_Rz",
            "rectangle: a = 1.0, 1.5, 2.0 for p ≤ 0.1, p = 0.7, p = 1.0, linear between",
            "circle: a = 2",
            "p = N_Ed/N_Rd, N_Rd = A_c·f_cd + A_s·f_yd",
            "f_cd = α_cc·f_ck/1.5, f_yd = f_yk/1.15",
            "e_y = M_z/N_Ed, e_z = M_y/N_Ed",
            "r_e = min(e_y/h, e_z/b)/max(e_y/h, e_z/b), r_λ = max(λ_y/λ_z, λ_z/λ_y)",
            "r_λ ≤ 2 and r_e ≤ 0.2: checks for each direction alone are enough",
        ),
        assumptions=(
            "h lies along the y-axis and b along the z-axis, as in Figure 5.8 of the code.",
            "The section has bars that are symmetric about both axes.",
        ),
        limitations=(
            SCOPE_EN,
            "The strengths about each axis are inputs. Find them for the same axial force, for example with mechanical/R-4506.",
            "The formula is a simple, mostly safe one. A full analysis of the section gives more.",
            "For a circle the two moments may also be joined to one, √(M_y² + M_z²).",
        ),
        sources=(en1992("5.8.9", "Biaxial bending."),),
        related=(
            "mechanical/R-4506",
            "mechanical/R-4504",
            "mechanical/R-4503",
        ),
        formula=_formula,
    )
)
