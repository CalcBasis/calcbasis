"""mechanical/R-9303 — Buckling of concrete domes, plain or with ribs (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9303"


def _ribbed(thick: float, width: float, depth: float, spacing: float) -> tuple[float, float]:
    """Thickness of equal area and thickness of equal inertia of a slab with ribs."""
    slab, rib = spacing * thick, width * depth
    area = slab + rib
    centre = (slab * thick / 2.0 + rib * (thick + depth / 2.0)) / area
    inertia = (
        spacing * thick**3 / 12.0
        + slab * (centre - thick / 2.0) ** 2
        + width * depth**3 / 12.0
        + rib * (thick + depth / 2.0 - centre) ** 2
    )
    return area / spacing, (12.0 * inertia / spacing) ** (1.0 / 3.0)


def _formula(v, ctx):
    t, radius = v["thickness"], 1000.0 * v["radius"]
    modulus = 1e6 * v["modulus"]  # kPa
    if t < 50.0:
        ctx.warn("thin_shell", "A concrete shell must be 50 mm thick at least (3.3.2).")
    names = ("rib_width", "rib_depth", "hoop_spacing", "meridian_spacing")
    ribs = [v[name] for name in names]
    result = {}
    if any(x is not None for x in ribs):
        if any(x is None for x in ribs):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: ribs need {', '.join(names)}.",
                hint="Give all four values, or none for a plain shell.",
            )
        width, depth, hoop, meridian = ribs
        if max(hoop, meridian) > 3000.0 * (1.0 + 1e-9) or max(hoop, meridian) > 2.0 * min(hoop, meridian) * (
            1.0 + 1e-9
        ):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: 5.4.1 asks for ribs at 3 m at most, and spacings that differ by a factor of 2 at most.",
                hint="Change the spacing of the ribs.",
            )
        if width >= min(hoop, meridian):
            raise CalcError("invalid_value", f"{CALC_ID}: the ribs touch each other.", hint="All sizes are in mm.")
        hoop_area, hoop_inertia = _ribbed(t, width, depth, hoop)
        long_area, long_inertia = _ribbed(t, width, depth, meridian)
        by_inertia = ((hoop_inertia**3 + 2.0 * t**3 + long_inertia**3) / 4.0) ** (1.0 / 3.0)
        by_area = 4.0 / (1.0 / hoop_area + 2.0 / t + 1.0 / long_area)
        allowed = 0.06 * modulus * (by_inertia / radius) ** 2 * math.sqrt(by_area / by_inertia)
        result.update({"inertia_thickness": by_inertia, "area_thickness": by_area})
    else:
        allowed = 0.06 * modulus * (t / radius) ** 2
        result["needed_thickness"] = radius * math.sqrt(v["load"] / (0.06 * modulus))
    if v["load"] > allowed * (1.0 + 1e-9):
        ctx.warn("buckles", "The load is above the allowed one. Use a thicker shell or add ribs.")
    result.update({"allowed_load": allowed, "utilization": 100.0 * v["load"] / allowed, "slenderness": radius / t})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of concrete domes, plain or with ribs (JGJ 22)",
        version="1.0.0",
        summary="Allowed even load of a concrete dome against buckling and the thickness it needs, for a plain shell or a shell with ribs in both directions, to JGJ 22.",
        keywords=(
            "dome buckling",
            "shell stability",
            "ribbed shell",
            "critical load",
            "thin shell",
            "球壳稳定",
            "旋转壳稳定性",
            "带肋壳",
            "折算厚度",
            "薄壳",
            "JGJ 22",
        ),
        inputs=(
            positive("load", "Even load at right angles to the shell, design value.", "kPa", "q_n"),
            positive(
                "radius",
                "Radius of the ball. For other shells of revolution take the largest radius of curvature.",
                "m",
                "r_s",
            ),
            positive("thickness", "Thickness of the shell between the ribs.", "mm", "t"),
            Param(
                "modulus",
                "Elastic modulus of the concrete.",
                unit="GPa",
                symbol="E_c",
                default=30.0,
                default_reason="C30",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("rib_width", "Width of the ribs, the same in both directions.", "mm", "b_r", False),
            positive("rib_depth", "Depth of the ribs below or above the shell.", "mm", "h_r", False),
            positive("hoop_spacing", "Distance between the ribs that run around.", "mm", "l_1", False),
            positive(
                "meridian_spacing",
                "Distance between the ribs that run up to the top, where it is largest.",
                "mm",
                "l'_1",
                False,
            ),
        ),
        outputs=(
            Output("allowed_load", "Allowed load.", "kPa", "q_a"),
            Output("utilization", "Load over allowed load.", "percent", "η"),
            Output("needed_thickness", "Thickness that a plain shell needs.", "mm", "t_n"),
            Output("inertia_thickness", "Thickness of a plain shell with the same stiffness.", "mm", "t_I"),
            Output("area_thickness", "Thickness of a plain shell with the same area.", "mm", "t_A"),
            Output("slenderness", "Radius over thickness.", "1", "λ"),
        ),
        formulas=(
            "Plain shell: q_n ≤ 0.06·E_c·(t/r_s)²",
            "Shell with ribs: q_n ≤ 0.06·E_c·(t_I/r_s)²·√(t_A/t_I)",
            "t_I = [(t_θI³ + 2·t³ + t_φI³)/4]^(1/3), t_A = 4/(1/t_θA + 2/t + 1/t_φA)",
            "t_θI = (12·I_1/l_1)^(1/3), t_θA = A_1/l_1, and t_φI, t_φA in the same way with l'_1",
        ),
        assumptions=(
            "The load is even and the shell has a regular form.",
            "I_1 and A_1 belong to one rib with the shell from the middle of one field to the middle of the next.",
        ),
        limitations=(
            SCOPE_SHELL,
            "The factor 0.06 covers dents, creep, cracks and safety for regular shells. Shells of irregular form need their own study.",
            "For ribbed shells the code asks for three rings of ribs at least.",
            "For a mainly vertical load take its part at right angles to the shell.",
        ),
        sources=(jgj22("5.3.3 and 5.4.1 to 5.4.3", "Stability of plain and ribbed shells."),),
        related=(
            "mechanical/R-9301",
            "mechanical/R-9304",
        ),
        formula=_formula,
    )
)
