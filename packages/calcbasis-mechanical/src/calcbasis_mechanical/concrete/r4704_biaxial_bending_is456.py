"""mechanical/R-4704 — Column bent about both axes (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
    sp16,
)

CALC_ID = "mechanical/R-4704"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    area, steel, load = v["gross_area"], v["steel_area"], v["axial_force"] * 1e3
    if steel >= area:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_area must be below gross_area.",
            hint="Give the area of all long bars and of the whole section.",
        )
    squash = 0.45 * f * (area - steel) + 0.75 * fy * steel
    if load >= squash:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of {squash / 1e3:.4g} kN.",
            hint="Use a larger section, stronger concrete or more steel.",
        )
    power = min(max(1.0 + (load / squash - 0.2) / 0.6, 1.0), 2.0)
    parts, result = [], {"axial_strength": squash / 1e3, "axial_ratio": load / squash, "exponent": power}
    for name, size in (("x", v["height"]), ("y", v["width"])):
        moment = v[f"moment_{name}"]
        if v["length"] is not None:
            least = load / 1e6 * max(v["length"] * 1e3 / 500.0 + size / 30.0, 20.0) if size is not None else None
            if least is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the least eccentricity needs length, height and width.",
                    hint="Give all three, or leave length out.",
                )
            result[f"least_moment_{name}"] = least
        parts.append(moment / v[f"strength_{name}"])
    use = parts[0] ** power + parts[1] ** power
    result["contour"] = use
    # both moments grow together until the formula gives 1
    result["utilization"] = 100.0 * use ** (1.0 / power)
    result["ratio_x"], result["ratio_y"] = parts
    if v["length"] is not None:
        short = [
            name
            for name, part in zip("xy", parts, strict=True)
            if part * v[f"strength_{name}"] < result[f"least_moment_{name}"] * (1.0 - 1e-9)
        ]
        if len(short) == 2:
            ctx.warn(
                "least_eccentricity_governs",
                "Both moments are below those of the least eccentricity. Use the least moment about one axis at a time.",
            )
        for name in "xy":
            alone = result[f"least_moment_{name}"] / v[f"strength_{name}"]
            if alone > 1.0 + 1e-9:
                ctx.warn(
                    f"least_moment_too_large_{name}",
                    f"The moment of the least eccentricity is above the strength about axis {name}.",
                )
    if use > 1.0 + 1e-9:
        ctx.warn("too_weak", "The column does not carry both moments together.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column bent about both axes (IS 456)",
        version="1.0.0",
        summary="Check of a column with axial force and moments about both axes by the load contour formula of IS 456:2000, clause 39.6.",
        keywords=(
            "biaxial bending",
            "load contour",
            "Bresler",
            "corner column",
            "IS 456",
            "SP 16",
            "印度规范",
            "双向偏心受压",
            "双向压弯",
            "角柱",
        ),
        inputs=(
            not_negative("axial_force", "Design axial force.", "kN", "P_u"),
            not_negative("moment_x", "Design moment in the direction of height, as a size.", "kN*m", "M_ux"),
            not_negative("moment_y", "Design moment in the direction of width, as a size.", "kN*m", "M_uy"),
            positive(
                "strength_x",
                "Moment strength in the direction of height for this axial force alone, see mechanical/R-4703.",
                "kN*m",
                "M_x1",
            ),
            positive(
                "strength_y", "Moment strength in the direction of width for this axial force alone.", "kN*m", "M_y1"
            ),
            positive("gross_area", "Area of the whole section.", "mm**2", "A_g"),
            positive("steel_area", "Area of all long bars.", "mm**2", "A_sc"),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            positive(
                "length", "Clear length of the column, to get the moments of the least eccentricity.", "m", "l", False
            ),
            positive("height", "Depth of the section, for the least eccentricity.", "mm", "h", False),
            positive("width", "Width of the section, for the least eccentricity.", "mm", "b", False),
        ),
        outputs=(
            Output("contour", "Value of the contour formula. At most 1.", "1", "U"),
            Output("utilization", "Moments over the ones that just fit, if both grow together.", "percent", "η"),
            Output("exponent", "Exponent of the formula.", "1", "α_n"),
            Output("axial_strength", "Axial strength for the exponent.", "kN", "P_uz"),
            Output("axial_ratio", "Axial force over this strength.", "1", "ν"),
            Output("ratio_x", "Moment over strength in the direction of height.", "1", "r_x"),
            Output("ratio_y", "Moment over strength in the direction of width.", "1", "r_y"),
            Output("least_moment_x", "Moment of the least eccentricity in the direction of height.", "kN*m", "M_x0"),
            Output("least_moment_y", "Moment of the least eccentricity in the direction of width.", "kN*m", "M_y0"),
        ),
        formulas=(
            "U = r_x^α_n + r_y^α_n ≤ 1, r_x = M_ux/M_x1, r_y = M_uy/M_y1",
            "P_uz = 0.45·f_ck·(A_g − A_sc) + 0.75·f_yk·A_sc, ν = P_u/P_uz",
            "α_n = 1 for ν ≤ 0.2; α_n = 1 + (ν − 0.2)/0.6 between; α_n = 2 for ν ≥ 0.8",
            "η = U^(1/α_n)",
            "M_x0 = P_u·max(l/500 + h/30, 20 mm), M_y0 = P_u·max(l/500 + b/30, 20 mm)",
        ),
        assumptions=("The moments already have the added moments of a slender column.",),
        limitations=(
            SCOPE_IS,
            "The least eccentricity counts about one axis at a time (25.4). Raise your moments yourself if one of them must be larger.",
            "The formula is an approximation. SP 16 uses the same one for its charts.",
        ),
        sources=(
            is456("39.6", "Axial force with moments about both axes."),
            is456("25.4", "Least eccentricity."),
            sp16("3.3", "The same formula with an example."),
        ),
        related=(
            "mechanical/R-4703",
            "mechanical/R-4705",
            "mechanical/R-4505",
        ),
        formula=_formula,
    )
)
