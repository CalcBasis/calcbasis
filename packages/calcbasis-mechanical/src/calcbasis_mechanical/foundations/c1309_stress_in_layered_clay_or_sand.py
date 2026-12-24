"""mechanical/C-1309 — Stress in the ground by Westergaard or Fröhlich (IS 8009)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is8009, positive, statics

CALC_ID = "mechanical/C-1309"
SCOPE = "Theory of elasticity as IS 8009 (Part 1):1976, Appendix B advises for the kind of soil."


def boussinesq(a: float, b: float, z: float) -> float:
    r = math.sqrt(a * a + b * b + z * z)
    return (math.atan(a * b / (z * r)) + a * b * z / r * (1.0 / (a * a + z * z) + 1.0 / (b * b + z * z))) / (
        2.0 * math.pi
    )


def westergaard(a: float, b: float, z: float) -> float:
    return math.atan(a * b / (z * math.sqrt(a * a + b * b + z * z))) / (2.0 * math.pi)


def froehlich(a: float, b: float, z: float) -> float:
    long, wide = math.hypot(a, z), math.hypot(b, z)
    first, second = math.atan(b / long), math.atan(a / wide)
    near = a / long * first + b / wide * second
    square = a * a + b * b + z * z
    far = a / long**3 * first + b / wide**3 * second + a * b / square * (1.0 / long**2 + 1.0 / wide**2)
    return (near + z * z / 2.0 * far) / (2.0 * math.pi)


def _formula(v, ctx):
    z, x, y = v["depth"], v["offset_x"], v["offset_y"]
    layered = v["soil"] == "layered_clay"
    squeeze = 1.0
    if layered:
        if v["poisson_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layered_clay needs poisson_ratio.",
                hint="From 0 to below 0.5. The usual charts take 0.",
            )
        if v["poisson_ratio"] > 0.49:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Westergaard's theory breaks down near a Poisson's ratio of 0.5.",
                hint="Use a value up to 0.49.",
            )
        squeeze = math.sqrt((1.0 - 2.0 * v["poisson_ratio"]) / (2.0 - 2.0 * v["poisson_ratio"]))
    if v["load_kind"] == "point":
        load = v["force"]
        if load is None:
            raise CalcError("missing_input", f"{CALC_ID}: a point load needs force.", hint="Load in kN.")
        square = x * x + y * y + z * z
        plain = 3.0 * load * z**3 / (2.0 * math.pi * square**2.5)
        if layered:
            deep = squeeze * z
            stress = load * deep / (2.0 * math.pi * (x * x + y * y + deep * deep) ** 1.5)
        else:
            stress = 2.0 * load * z**4 / (math.pi * square**3)
    else:
        if v["pressure"] is None or v["length"] is None or v["width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangle needs pressure, length and width.",
                hint="The offsets count from the middle of the rectangle.",
            )

        def total(corner, deep):
            across = (v["length"] / 2.0 - x, v["length"] / 2.0 + x)
            along = (v["width"] / 2.0 - y, v["width"] / 2.0 + y)
            return sum(math.copysign(corner(abs(a), abs(b), deep), a * b) for a in across for b in along)

        plain = v["pressure"] * total(boussinesq, z)
        stress = v["pressure"] * (total(westergaard, squeeze * z) if layered else total(froehlich, z))
    return {"stress": stress, "boussinesq_stress": plain, "ratio": stress / plain}


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground by Westergaard or Fröhlich (IS 8009)",
        version="1.0.0",
        summary="Vertical stress below a point load or a loaded rectangle in clay with thin stiff layers (Westergaard) or in sand that gets stiffer with depth (Fröhlich, concentration factor 4), next to the result of Boussinesq.",
        keywords=(
            "夹薄砂层的黏土 荷载扩散",
            "load spread in clay with thin sand layers",
            "stress in the ground",
            "Westergaard",
            "Fröhlich",
            "Froehlich",
            "concentration factor",
            "layered clay",
            "varved clay",
            "sand",
            "anisotropic soil",
            "Boussinesq",
            "附加应力",
            "地基应力",
            "韦斯特加德",
            "弗罗利克",
            "应力集中系数",
            "层状黏土",
            "各向异性地基",
            "IS 8009",
        ),
        inputs=(
            Param(
                "soil",
                "layered_clay for clay with many thin, stiff layers (Westergaard). sand for sand that gets stiffer with depth (Fröhlich).",
                kind="choice",
                choices=("layered_clay", "sand"),
            ),
            Param(
                "load_kind",
                "point for a single load, rectangle for an even pressure on a rectangle.",
                kind="choice",
                choices=("point", "rectangle"),
                default="rectangle",
                default_reason="usual footing",
            ),
            positive("depth", "Depth of the point below the load.", "m", "z"),
            positive("force", "Point load.", "kN", "Q", False),
            positive("pressure", "Even pressure on the rectangle.", "kPa", "q", False),
            positive("length", "Length of the rectangle, along x.", "m", "L", False),
            positive("width", "Width of the rectangle, along y.", "m", "B", False),
            Param(
                "offset_x",
                "Distance of the point from the middle of the load along x.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="below the middle, where the stress is largest",
            ),
            Param(
                "offset_y",
                "Distance of the point from the middle of the load along y.",
                unit="m",
                symbol="y",
                default=0.0,
                default_reason="below the middle, where the stress is largest",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the clay between the stiff layers, for layered_clay.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
                required=False,
            ),
        ),
        outputs=(
            Output("stress", "Vertical stress from the load at the point.", "kPa", "σ_z"),
            Output("boussinesq_stress", "The same with Boussinesq's theory for even, elastic soil.", "kPa", "σ_zB"),
            Output("ratio", "Stress over the stress by Boussinesq.", "1", "r_σ"),
        ),
        formulas=(
            "η = √((1 − 2·ν)/(2 − 2·ν))",
            "σ_z = Q·η·z/(2·π·(x² + y² + η²·z²)^1.5) (Westergaard, point load)",
            "σ_z = 2·Q·z⁴/(π·(x² + y² + z²)³) (Fröhlich, point load, factor 4)",
            "σ_z = q/(2·π)·Σ atan(a·b/(η·z·√(a² + b² + η²·z²))) (Westergaard, sum over the corners)",
        ),
        assumptions=(
            "The load lies on the surface of a deep ground, or its depth is left out, which is on the safe side.",
            "Westergaard: the soil cannot move sideways at all.",
            "Fröhlich: the stiffness of the sand grows with depth, concentration factor 4 as in IS 8009.",
        ),
        limitations=(
            SCOPE,
            "IS 8009 gives these theories as charts. The formulas here are our own solution of the same theories, checked by numerical integration.",
            "IS 8009 advises Boussinesq for soft clay and for mixed soil (C-1303), Westergaard for strongly overconsolidated clay and Fröhlich for sand.",
            "Below a wide load Westergaard gives less stress than Boussinesq. Use it only where the stiff layers are proven.",
        ),
        sources=(
            is8009("Appendix B, B-3 to B-6", "Choice of the theory, the factor η and the concentration factor 4."),
            statics,
        ),
        related=(
            "mechanical/C-1302",
            "mechanical/C-1303",
            "mechanical/C-1308",
        ),
        formula=_formula,
    )
)
