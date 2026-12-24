"""mechanical/R-7504 — Precast frame joint with unbonded tendons and energy bars (JGJ/T 140)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    cube,
    gb50010,
    stress_block,
)
from ._column import solve
from ._prestress import MODULUS
from .r7501_prestressed_seismic_beam import jgj140

CALC_ID = "mechanical/R-7504"
# ultimate strength of the bars in MPa (GB/T 50010, Table 4.2.2-1) and the factor for strain that enters the grouted bar
BARS_ULTIMATE = {"HRB400": (540.0, 4.0), "HRB500": (630.0, 5.0)}


def bar_stress(strain, steel):
    """Stress of the energy bars (6.3.2)."""
    fyk, _, modulus = STEEL[steel]
    first = fyk / modulus
    if strain <= first:
        return modulus * strain
    return fyk + (BARS_ULTIMATE[steel][0] - fyk) / (0.075 - first) * (min(strain, 0.075) - first)


def tendon_stress(strain, ultimate, modulus):
    """Stress of the unbonded tendons (6.3.2)."""
    first = 0.9 * ultimate / modulus
    if strain <= first:
        return modulus * strain
    return 0.9 * ultimate + 0.05 * ultimate / (0.02 - first) * (min(strain, 0.02) - first)


def _formula(v, ctx):
    b, h, h0, top = v["width"], v["height"], v["effective_depth"], v["compression_cover"]
    if not (top < h / 2.0 < h0 < h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars must lie near the top and the bottom of the beam.",
            hint="Check height, effective_depth and compression_cover, all in mm.",
        )
    steel, grade = v["steel"], v["concrete"]
    fy = STEEL[steel][1]
    fc = CONCRETE[grade][0]
    alpha, beta = stress_block(grade)
    if cube(grade) < 40.0:
        ctx.warn("weak_concrete", "Such frames must have concrete of at least C40 (3.3.1).")
    pull, push, tendons = v["bar_area"], v["bottom_bar_area"], v["tendon_area"]
    initial, ultimate, modulus = v["effective_stress"], v["ultimate_strength"], v["tendon_modulus"]
    if initial >= 0.9 * ultimate:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_stress is above 0.9 times the strength of the tendon.",
            hint="Typical values are 0.4 to 0.6 times the strength.",
        )
    working = initial + 100.0
    depth = max((tendons * working + (pull - push) * fy) / (alpha * fc * b), 2.0 * top)
    if depth >= h0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete crushes before the bars yield.",
            hint="Use a larger beam or fewer tendons.",
        )
    bars = pull * fy * (h0 - depth / 2.0) - push * fy * (top - depth / 2.0)
    cable = tendons * working * (h - depth) / 2.0
    pressed = pull * fy - push * fy + tendons * working
    lasting = 0.6 * 0.75 * tendons * initial
    quake = 0.6 * 0.75 * pressed

    def opened(angle):
        """Pressed depth, strain of the bars and added strain of the tendons for a turn of the joint."""

        def state(x0):
            strain = max(angle * (h0 - x0), 0.0) / (
                v["free_length"] + BARS_ULTIMATE[steel][1] * v["energy_bar_diameter"]
            )
            added = v["gaps"] * max(angle * (h / 2.0 - x0), 0.0) / v["tendon_length"]
            return strain, added

        def rest(x0):
            strain, added = state(x0)
            force = (
                tendons * tendon_stress(initial / modulus + added, ultimate, modulus)
                + pull * bar_stress(strain, steel)
                - 1.25 * push * fy
            )
            return x0 - force / (alpha * beta * b * fc)

        x0 = solve(rest, 0.0, h)
        return (x0, *state(x0))

    _, _, small = opened(0.02)
    x0, strain, added = opened(0.035)
    if x0 <= 1e-6 * h:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the prestress does not press the joint enough.",
            hint="Use more tendons, or fewer bars at the bottom.",
        )
    whole = initial / modulus + added
    allowed = 0.90 * ultimate - modulus * small
    if initial > allowed * (1.0 + 1e-9):
        ctx.warn(
            "prestress_too_high",
            "The tendons would leave the elastic range when the joint turns by 0.02. Lower the prestress or make them longer.",
        )
    if strain > 0.065 * (1.0 + 1e-9):
        ctx.warn("bars_may_break", "The energy bars stretch too much. Make their free length longer.")
    if whole > 0.02 * (1.0 + 1e-9):
        ctx.warn("tendons_may_break", "The tendons stretch too much. Make them longer or lower the prestress.")
    result = {
        "moment_strength": (bars + cable) / 1e6,
        "bar_moment": bars / 1e6,
        "tendon_moment": cable / 1e6,
        "pressed_depth": depth,
        "shear_strength": lasting / 1000.0,
        "seismic_shear_strength": quake / 1000.0,
        "bar_strain": strain,
        "tendon_strain": whole,
        "open_depth": x0,
        "allowed_prestress": allowed,
    }
    if v["moment"] is not None:
        result["moment_utilization"] = 100.0 * v["bending_factor"] * v["moment"] * 1e6 / (bars + cable)
        if result["moment_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the strength of the joint.")
    if v["shear"] is not None:
        result["shear_utilization"] = 100.0 * v["shear_factor"] * v["shear"] * 1000.0 / quake
        if result["shear_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("slips", "The shear force is above the friction in the joint.")
    if v["gravity_shear"] is not None:
        result["least_bars"] = v["gravity_shear"] * 1000.0 / (0.85 * STEEL[steel][0])
        if min(pull, push) < result["least_bars"] * (1.0 - 1e-9):
            ctx.warn("too_few_bars", "The energy bars cannot carry the gravity loads if the tendons fail (6.3.8).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Precast frame joint with unbonded tendons and energy bars (JGJ/T 140)",
        version="1.0.0",
        summary="Bending and shear strength at the end of a precast beam that unbonded tendons press against the column, and the strains of tendons and energy bars when the joint opens, to JGJ/T 140, 6.3.",
        keywords=(
            "precast frame",
            "unbonded post-tensioning",
            "energy dissipating bars",
            "self-centering",
            "gap opening",
            "dry joint",
            "无粘结预应力",
            "全装配混凝土框架",
            "耗能钢筋",
            "自复位",
            "梁柱结合面",
            "缝隙张开",
            "JGJ/T 140",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "From the pressed edge to the pulled energy bars.", "mm", "h_0"),
            positive("compression_cover", "From the pressed edge to the energy bars there.", "mm", "a'_s"),
            CONCRETE_GRADE,
            Param("steel", "Grade of the energy bars.", kind="choice", choices=("HRB400", "HRB500")),
            positive("bar_area", "Area of the pulled energy bars through the joint.", "mm**2", "A_s"),
            positive("bottom_bar_area", "Area of the pressed energy bars.", "mm**2", "A'_s"),
            positive("energy_bar_diameter", "Diameter of the energy bars.", "mm", "d_b"),
            positive("free_length", "Length without bond of the energy bars beside the joint.", "mm", "L_u"),
            positive("tendon_area", "Area of the unbonded tendons, at half of the height.", "mm**2", "A_p"),
            positive("effective_stress", "Stress of the tendons after all losses.", "MPa", "σ_pe"),
            Param(
                "ultimate_strength",
                "Characteristic strength of the tendons.",
                unit="MPa",
                symbol="f_ptk",
                default=1860.0,
                default_reason="usual strand",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MODULUS,
            positive(
                "tendon_length", "Length without bond of the tendons, for example from anchor to anchor.", "mm", "L_ups"
            ),
            Param(
                "gaps",
                "Number of joints that open along this length.",
                whole=True,
                unit="1",
                symbol="m",
                hard_min=1.0,
                hard_max=100.0,
            ),
            positive("moment", "Design moment with the earthquake.", "kN*m", "M", False),
            positive("shear", "Design shear force with the earthquake.", "kN", "V", False),
            positive("gravity_shear", "Shear force of the characteristic dead and live loads.", "kN", "V_k", False),
            Param(
                "bending_factor",
                "Factor γ_RE for bending.",
                unit="1",
                symbol="γ_1",
                default=0.75,
                default_reason="beams in bending, GB 50011, 5.4.2",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "shear_factor",
                "Factor γ_RE for shear.",
                unit="1",
                symbol="γ_2",
                default=0.85,
                default_reason="shear, GB 50011, 5.4.2",
                hard_min=0.5,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength of the joint.", "kN*m", "M_u"),
            Output("moment_utilization", "Moment with γ_RE over strength.", "percent", "η_M"),
            Output("bar_moment", "Part of the energy bars.", "kN*m", "M_s"),
            Output("tendon_moment", "Part of the tendons.", "kN*m", "M_p"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("shear_strength", "Shear strength without an earthquake.", "kN", "V_u"),
            Output("seismic_shear_strength", "Shear strength with an earthquake, before γ_RE.", "kN", "V_uE"),
            Output("shear_utilization", "Shear force with γ_RE over strength.", "percent", "η_V"),
            Output("bar_strain", "Strain of the energy bars when the joint turns by 0.035. At most 0.065.", "1", "ε_s"),
            Output("tendon_strain", "Strain of the tendons then. At most 0.02.", "1", "ε_p"),
            Output("open_depth", "Pressed depth then.", "mm", "x_0"),
            Output("allowed_prestress", "Largest stress of the tendons after losses.", "MPa", "σ_pmax"),
            Output(
                "least_bars",
                "Least area of the energy bars at the top and at the bottom. Only with gravity_shear.",
                "mm**2",
                "A_smin",
            ),
        ),
        formulas=(
            "M_u = M_s + M_p, M_p = A_p·σ_p·(h − x)/2, σ_p = σ_pe + 100 MPa",
            "M_s = A_s·f_y·(h_0 − x/2) − A'_s·f_y·(a'_s − x/2)",
            "x = (A_p·σ_p + A_s·f_y − A'_s·f_y)/(α_1·f_c·b) ≥ 2·a'_s",
            "V_u = μ·ψ·A_p·σ_pe, V_uE = μ·ψ·(A_s·f_y − A'_s·f_y + A_p·σ_p), μ = 0.6, ψ = 0.75",
            "ε_s = θ·(h_0 − x_0)/(L_u + α_b·d_b), α_b = 4 for HRB400, 5 for HRB500",
            "ε_p = σ_pe/E_p + m·θ·(h/2 − x_0)/L_ups, θ = 0.035",
            "x_0 = [A_p·σ_p(ε_p) + A_s·σ_s(ε_s) − 1.25·A'_s·f_y]/(α_1·β_1·b·f_c)",
            "σ_pmax = 0.90·f_ptk − E_p·m·θ·(h/2 − x_0)/L_ups with θ = 0.02",
            "A_smin = V_k/(0.85·f_yk), η_M = γ_1·M/M_u, η_V = γ_2·V/V_uE",
        ),
        assumptions=(
            "The beam stays whole and turns about its pressed corner. Only the gap at the column opens.",
            "The stress of steel above its yield point rises in a straight line, as in 6.3.2.",
        ),
        limitations=(
            "Follows JGJ/T 140-2019. No newer edition was found in December 2026; check before use.",
            "Only for frames without bond between beam and column, with grouted or mechanically fixed energy bars.",
            "The code limits ε_p to the strain at which the stress reaches 0.95·f_ptk. In its own curve this is 0.02.",
            "The confinement of the pressed corner, the anchors, the columns and the limits of 6.3.9 are not checked.",
        ),
        sources=(
            jgj140("6.3.2 and 6.3.3", "Steel curves and bending strength."),
            jgj140("6.3.4", "Shear strength."),
            jgj140("6.3.5 to 6.3.8", "Prestress, strains and least bars."),
            gb50010("4.2.2", "Ultimate strength of the bars."),
        ),
        related=(
            "mechanical/R-7501",
            "mechanical/R-7102",
        ),
        formula=_formula,
    )
)
