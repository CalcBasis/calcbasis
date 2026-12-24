"""mechanical/R-7404 — Beam with fibre-reinforced polymer tendons: bending (JGJ 369)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    cube,
    gb50010,
    need_together,
)
from ._prestress import jgj369
from ._strengthen import (
    root,
)

CALC_ID = "mechanical/R-7404"
CRUSH_STRAIN, PEAK = 0.0033, 0.002
SURROUNDINGS = {
    "carbon": {"indoor": 1.0, "outdoor": 1.1, "harsh": 1.2},
    "aramid": {"indoor": 1.2, "outdoor": 1.3, "harsh": 1.5},
}  # table 3.2.4
LASTING = {"carbon": 1.4, "aramid": 2.0}  # 3.2.5


def _formula(v, ctx):
    if cube(v["concrete"]) > 50.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only concrete up to C50 is covered.",
            hint="The factors for a lower strain of the concrete hold up to C50.",
        )
    fc = CONCRETE[v["concrete"]][0]
    b, h, h0, hp, top = v["width"], v["height"], v["effective_depth"], v["tendon_depth"], v["top_bar_edge"]
    if max(h0, hp) >= h or top >= min(h0, hp):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the depths do not fit the section.",
            hint="Measure them from the compression face.",
        )
    wide, thick = b, 0.0
    if need_together(
        CALC_ID,
        "Give both for a T-shaped beam and none for a rectangle.",
        flange_width=v["flange_width"],
        flange_height=v["flange_height"],
    ):
        wide, thick = v["flange_width"], v["flange_height"]
        if wide < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: flange_width is below width.",
                hint="Give the whole effective width of the flange.",
            )
    fy = STEEL[v["steel"]][1]
    outside = SURROUNDINGS[v["fibre"]][v["surroundings"]]
    ffd = v["tendon_strength"] / (1.4 * outside)
    lasting = v["tendon_strength"] / (outside * LASTING[v["fibre"]])
    start, modulus, tendons = v["zero_stress"], v["tendon_modulus"], v["tendons"]
    if start >= ffd:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: zero_stress is above the design strength of the tendon ({ffd:.4g} MPa).",
            hint="Tension the tendon less.",
        )
    pull = fy * v["bars"]
    balanced_steel = 0.8 * CRUSH_STRAIN / (CRUSH_STRAIN + fy / STEEL[v["steel"]][2]) * h0
    balanced_tendon = 0.8 * CRUSH_STRAIN / (CRUSH_STRAIN + (ffd - start) / modulus) * hp

    def block(x, factor):
        """push of the concrete and its moment about the compression face"""
        deep = min(x, thick)
        return factor * fc * (b * x + (wide - b) * deep), factor * fc * (b * x**2 + (wide - b) * deep**2) / 2.0

    def shape(strain):
        """β_1 and α_1 of 10.3.4 for a strain of the concrete below its limit"""
        if strain <= PEAK:
            beta = (4.0 * PEAK - strain) / (6.0 * PEAK - 2.0 * strain)
            return beta, (strain / PEAK - strain**2 / (3.0 * PEAK**2)) / beta
        part = PEAK / strain
        beta = 2.0 - (6.0 - part**2) / (6.0 - 2.0 * part)
        return beta, (1.0 - part / 3.0) / beta

    def crushed(push):
        def stress(x):
            return start + modulus * CRUSH_STRAIN * (0.8 * hp / x - 1.0)

        x = root(lambda x: block(x, 1.0)[0] + push - pull - stress(x) * tendons, 1e-6 * h, 0.8 * hp + h)
        return x, stress(x), CRUSH_STRAIN, block(x, 1.0)[1]

    def broken(push):
        def depth(strain):
            return hp * strain / (strain + (ffd - start) / modulus)

        def balance(strain):
            beta, alpha = shape(strain)
            return block(beta * depth(strain), alpha)[0] + push - pull - ffd * tendons

        strain = root(balance, 1e-9, CRUSH_STRAIN)
        beta, alpha = shape(strain)
        x = beta * depth(strain)
        return x, ffd, strain, block(x, alpha)[1]

    def solve_section(push):
        found = crushed(push)
        return found if found[0] >= balanced_tendon else broken(push)

    push = fy * v["top_bars"]
    x, stress, strain, turn = solve_section(push)
    if push > 0.0 and x < 2.0 * top:
        push = 0.0
        x, stress, strain, turn = solve_section(0.0)
        ctx.warn("top_bars_left_out", "The compressed zone is too flat for the top bars. They are left out.")
    if x > balanced_steel * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars do not yield before the concrete crushes (x = {x:.4g} mm, limit {balanced_steel:.4g} mm).",
            hint="Take fewer tendons or a larger section.",
        )
    strength = pull * h0 + stress * tendons * hp - turn - push * top
    breaks = stress >= ffd * (1.0 - 1e-9)
    if breaks:
        ctx.warn(
            "tendon_breaks_first",
            "The tendon breaks before the concrete crushes. This failure comes with little warning.",
        )
    result = {
        "strength": strength / 1e6,
        "tendon_stress": stress,
        "tendon_design_strength": ffd,
        "lasting_strength": lasting,
        "concrete_strain": 1000.0 * strain,
        "block_depth": x,
        "balanced_tendon_depth": balanced_tendon,
        "balanced_steel_depth": balanced_steel,
    }
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] * 1e6 / strength
        if v["moment"] * 1e6 > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The moment is above the strength.")
    if v["service_stress"] is not None:
        result["lasting_utilization"] = 100.0 * v["service_stress"] / lasting
        if v["service_stress"] > lasting * (1.0 + 1e-9):
            ctx.warn(
                "lasting_stress",
                "The lasting stress in the tendon is too high. The fibres could break after some years.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam with fibre-reinforced polymer tendons: bending (JGJ 369)",
        version="1.0.0",
        summary="Bending strength of a rectangular or T-shaped concrete beam with prestressed carbon or aramid fibre tendons and steel bars, whether the concrete crushes first or the tendon breaks first, to JGJ 369.",
        keywords=(
            "prestressed concrete",
            "FRP tendon",
            "CFRP tendon",
            "aramid",
            "fibre tendon",
            "bending strength",
            "纤维增强复合材料预应力筋",
            "碳纤维筋",
            "芳纶纤维筋",
            "预应力",
            "受弯承载力",
            "JGJ 369",
        ),
        inputs=(
            Param("fibre", "Fibre of the tendon.", kind="choice", choices=("carbon", "aramid")),
            Param(
                "surroundings",
                "indoor, outdoor, or harsh: sea, corrosive or alkaline surroundings.",
                kind="choice",
                choices=("indoor", "outdoor", "harsh"),
            ),
            positive("width", "Width of the web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("flange_width", "Effective width of the compressed flange.", "mm", "b_f", False),
            positive("flange_height", "Thickness of this flange.", "mm", "h_f", False),
            CONCRETE_GRADE,
            BARS,
            positive("bars", "Steel bars in tension.", "mm**2", "A_s"),
            positive("effective_depth", "Depth from the compression face to these bars.", "mm", "h_0"),
            zero("top_bars", "Steel bars in compression.", "mm**2", "A_s2", "left out"),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("tendons", "Area of the fibre tendons, with the resin.", "mm**2", "A_fp"),
            positive("tendon_depth", "Depth from the compression face to the tendons.", "mm", "h_0p"),
            positive("tendon_strength", "Characteristic strength of the tendon, from the maker.", "MPa", "f_fpk"),
            positive("tendon_modulus", "Modulus of the tendon, from the maker.", "MPa", "E_fp"),
            positive(
                "zero_stress",
                "Stress of the tendon after losses when the concrete next to it has no stress.",
                "MPa",
                "σ_fp0",
            ),
            positive("moment", "Design moment.", "kN*m", "M", False),
            not_negative(
                "service_stress", "Stress of the tendon in use under the lasting loads.", "MPa", "σ_fps", False
            ),
        ),
        outputs=(
            Output("utilization", "Moment against the strength.", "percent", "η"),
            Output("strength", "Bending strength.", "kN*m", "M_u"),
            Output("tendon_stress", "Stress of the tendon at failure.", "MPa", "σ_fp"),
            Output("tendon_design_strength", "Design strength of the tendon.", "MPa", "f_fpd"),
            Output("lasting_strength", "Design strength of the tendon for lasting loads.", "MPa", "f_fpc"),
            Output("lasting_utilization", "Lasting stress against this strength.", "percent", "η_c"),
            Output("concrete_strain", "Strain of the concrete at the edge at failure.", "mm/m", "ε_c"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("balanced_tendon_depth", "Depth of the block below which the tendon breaks first.", "mm", "x_fb"),
            Output("balanced_steel_depth", "Depth of the block above which the bars do not yield.", "mm", "x_b"),
        ),
        formulas=(
            "f_fpd = f_fpk/(1.4·γ_e), f_fpc = f_fpk/(γ_e·γ_fc); γ_fc = 1.4 for carbon, 2.0 for aramid",
            "x_fb = 0.8·0.0033/(0.0033 + (f_fpd − σ_fp0)/E_fp)·h_0p",
            "x ≥ x_fb: σ_fp = σ_fp0 + 0.0033·E_fp·(0.8·h_0p/x − 1), α_1 = 1",
            "x < x_fb: σ_fp = f_fpd, x = β_1·h_0p·ε_c/(ε_c + (f_fpd − σ_fp0)/E_fp), α_1 and β_1 from ε_c",
            "ε_c ≤ 0.002: β_1 = (0.008 − ε_c)/(0.012 − 2·ε_c), α_1·β_1 = ε_c/0.002 − ε_c²/(3·0.002²)",
            "ε_c > 0.002: β_1 = 2 − (6 − k²)/(6 − 2·k), α_1·β_1 = 1 − k/3, k = 0.002/ε_c",
            "α_1·f_c·(b·x + (b_f − b)·h_f) + f_y·A_s2 = f_y·A_s + σ_fp·A_fp, for x < h_f with b_f·x",
            "M_u = f_y·A_s·h_0 + σ_fp·A_fp·h_0p − f_y·A_s2·a_2 − moment of the concrete about the top face",
        ),
        assumptions=(
            "Plane sections stay plane. The tendon is bonded and stays elastic until it breaks.",
            "The concrete has no strength in tension.",
        ),
        limitations=(
            "Follows JGJ 369-2016, chapter 10.",
            "The printed formula 10.3.3 divides by E_s. The modulus of the tendon belongs there, as in 10.3.4, and it is used here.",
            "If the block is flatter than 2·a_2, the top bars are left out. This is safe.",
            "Not for tendons as top bars over the supports of continuous beams, nor for frames in earthquake zones (10.1.1).",
            "Bent tendons have a lower strength at the bend (10.3.7).",
            "The maker's tests give strength and modulus. Table 3.2.3 asks for 1800 MPa and 140 GPa for carbon, 1300 MPa and 65 GPa for aramid at least.",
        ),
        sources=(
            jgj369(
                "10.1.1, 10.3.1 to 10.3.7, 10.4.1, 3.2.3 to 3.2.5",
                "Bending with fibre tendons and strength of the tendons.",
            ),
            gb50010("4.1.4, 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-7001",
            "mechanical/R-8609",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
