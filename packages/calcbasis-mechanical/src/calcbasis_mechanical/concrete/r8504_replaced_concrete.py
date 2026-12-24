"""mechanical/R-8504 — Beam or column with replaced concrete (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import positive, zero
from ._beam import (
    gb50010,
)
from ._strengthen import (
    CRUSH,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    STEEL_MODULUS,
    gb50367,
    old_limit,
    root,
)

CALC_ID = "mechanical/R-8504"


def _formula(v, ctx):
    if v["effective_depth"] >= v["depth"] or v["top_bar_edge"] >= v["effective_depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below depth, and top_bar_edge below effective_depth.",
            hint="Measure both from the compression face.",
        )
    b, h, h0, top = v["width"], v["depth"], v["effective_depth"], v["top_bar_edge"]
    old, new, fy, cut = (
        v["old_concrete_strength"],
        v["new_concrete_strength"],
        v["old_steel_strength"],
        v["replaced_depth"],
    )
    if cut > h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: replaced_depth is larger than depth.",
            hint="Give the depth of the new concrete from the compression face.",
        )
    if new < old:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the new concrete must be stronger than the old one.",
            hint="6.3.1 asks for one grade more, and at least C25.",
        )
    pull, push = fy * v["bars"], fy * v["top_bars"]
    limit = old_limit(fy) * h0

    def block(x):
        """force of the compressed concrete and its moment about the tension bars"""
        fresh = new * b * min(x, cut)
        rest = old * b * max(x - cut, 0.0)
        return fresh + rest, fresh * (h0 - min(x, cut) / 2.0) + rest * (h0 - (x + cut) / 2.0)

    if v["member"] == "beam":
        if v["moment"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a beam needs moment.", hint="Give the design moment after the work."
            )
        x = root(lambda x: block(x)[0] + push - pull, 0.0, h)
        if x > limit:
            ctx.warn(
                "much_steel",
                "The compression zone is deeper than the balanced depth. The strength is taken at that depth.",
            )
            x = limit
        if push > 0.0 and x < 2.0 * top:
            strength = pull * (h0 - top)
        else:
            strength = block(x)[1] + push * (h0 - top)
        use = v["moment"] * 1e6 / strength
        result = {"bending_strength": strength / 1e6}
    else:
        if v["force"] is None or v["buckling_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a column needs force and buckling_length.",
                hint="Give both, and moment for an eccentric force.",
            )
        slender = 1000.0 * v["buckling_length"] / min(b, h)
        factor = stability(slender)
        if factor is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slenderness {slender:.3g} is above 50.",
                hint="Shorten the free length of the column.",
            )
        share = 1.0 if v["propped"] == "yes" else 0.8
        central = 0.9 * factor * (old * b * (h - cut) + share * new * b * cut + pull + push)
        result = {"central_strength": central / 1e3, "stability_factor": factor}
        strength, x = central, None
        if v["moment"]:
            off = 1e3 * v["moment"] / v["force"] + max(20.0, h / 30.0)
            arm = off + h / 2.0 - (h - h0)

            def far(x):
                return min(max(STEEL_MODULUS * CRUSH * (0.8 * h0 / x - 1.0), -fy), fy)

            def balance(x):
                whole, turn = block(min(x, h))
                return (whole + push - far(x) * v["bars"]) * arm - turn - push * (h0 - top)

            x = root(balance, 1e-4 * h, 1.5 * h)
            bent = block(min(x, h))[0] + push - far(x) * v["bars"]
            strength = min(central, bent)
            result.update({"eccentric_strength": bent / 1e3, "eccentricity": off, "bar_stress": far(x)})
            if push > 0.0 and x < 2.0 * top:
                ctx.warn(
                    "flat_block",
                    "The compressed zone is so flat that the bars in it may not yield. Check with R-4105 as well.",
                )
            x = min(x, h)
        use = v["force"] * 1e3 / strength
        result["axial_strength"] = strength / 1e3
    if x is not None:
        result["block_depth"] = x
        if cut < x * (1.0 - 1e-9):
            ctx.warn(
                "old_concrete_used",
                "The compressed zone is deeper than the new concrete, so that part of the old concrete still counts. Make sure that this part is sound.",
            )
    if use > 1.0 + 1e-9:
        ctx.warn("too_weak", "The member is still too weak.")
    return {"utilization": 100.0 * use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Beam or column with replaced concrete (GB 50367)",
        version="1.0.0",
        summary="Strength of a concrete beam, or of a column under a central or eccentric force, after weak concrete in the compression zone was cut out and replaced with new concrete, to GB 50367.",
        keywords=(
            "strengthening",
            "replaced concrete",
            "concrete replacement",
            "repair",
            "column",
            "beam",
            "compression zone",
            "置换混凝土加固",
            "置换法",
            "受压区混凝土",
            "轴心受压",
            "偏心受压",
            "受弯",
            "GB 50367",
        ),
        inputs=(
            Param(
                "member",
                "beam: bending. column: a column under a force, with moment if it is eccentric.",
                kind="choice",
                choices=("beam", "column"),
            ),
            positive(
                "moment",
                "Design moment after the work. For a column with its second-order part; left out for a central force.",
                "kN*m",
                "M",
                False,
            ),
            positive("force", "Design axial force of the column.", "kN", "N", False),
            positive("buckling_length", "Buckling length of the column.", "m", "l_0", False),
            positive("width", "Width of the section.", "mm", "b"),
            positive("depth", "Depth of the section in the direction of bending.", "mm", "h"),
            positive(
                "effective_depth",
                "Depth from the compression face to the old tension bars, or to the bars on the far side.",
                "mm",
                "h_0",
            ),
            positive(
                "replaced_depth",
                "Depth of the new concrete from the compression face, over the whole width.",
                "mm",
                "h_n",
            ),
            OLD_CONCRETE,
            Param(
                "new_concrete_strength",
                "Design compressive strength of the new concrete. Up to 23.1 MPa (C50).",
                unit="MPa",
                symbol="f_c",
                default=14.3,
                default_reason="C30",
                hard_min=11.9,
                hard_max=23.1,
            ),
            positive("bars", "Old tension bars, or bars on the far side.", "mm**2", "A_s0"),
            OLD_STEEL,
            zero("top_bars", "Old compression bars.", "mm**2", "A_s2", "left out"),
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
            Param(
                "propped",
                "The column was propped and unloaded while the concrete was replaced. Only for the central strength.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="safe choice",
            ),
        ),
        outputs=(
            Output("utilization", "Moment or force against the strength.", "percent", "η"),
            Output("bending_strength", "Bending strength of the beam.", "kN*m", "M_u"),
            Output("axial_strength", "Strength of the column that counts.", "kN", "N_u"),
            Output("central_strength", "Strength under a central force.", "kN", "N_c"),
            Output("eccentric_strength", "Strength at this eccentricity.", "kN", "N_e"),
            Output("eccentricity", "Eccentricity with the extra one.", "mm", "e_i"),
            Output("block_depth", "Depth of the stress block.", "mm", "x_n"),
            Output("bar_stress", "Stress in the bars on the far side, tension positive.", "MPa", "σ_s0"),
            Output("stability_factor", "Stability factor.", "1", "φ"),
        ),
        formulas=(
            "Beam: f_c·b·h_n + f_c0·b·(x_n − h_n) = f_y0·A_s0 − f_y0·A_s2",
            "M_u = f_c·b·h_n·(h_0 − h_n/2) + f_c0·b·(x_n − h_n)·(h_0 − (x_n + h_n)/2) + f_y0·A_s2·(h_0 − a_2)",
            "With h_n ≥ x_n the new concrete alone carries the push: f_c·b·x_n",
            "N_c = 0.9·φ·(f_c0·b·(h − h_n) + α_c·f_c·b·h_n + f_y0·(A_s0 + A_s2)), α_c = 0.8, with props 1",
            "N_e = f_c·b·h_n + f_c0·b·(x_n − h_n) + f_y0·A_s2 − σ_s0·A_s0, N_e·e = M_u of the same section, e = e_i + h/2 − (h − h_0)",
            "e_i = M/N + max(20 mm, h/30)",
            "σ_s0 = 0.0033·E_s·(0.8·h_0/x_n − 1), from −f_y0 to f_y0",
            "N_u = min(N_c, N_e)",
        ),
        assumptions=(
            "The joint between the old and the new concrete is made as the code asks, so that the section works as one (6.1.4).",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The old concrete that stays must have at least the grade of the old design (6.1.3), and the new concrete one grade more and at least C25 (6.3.1).",
            "The section is a rectangle with the new concrete over its whole width. Concrete up to C50, so α_1 = 1.",
            "The work takes strength away for a while. Prop the member and check it in that state.",
        ),
        sources=(
            gb50367("6.1.3, 6.2.1 to 6.2.3, 6.3.1", "Strength of members with replaced concrete."),
            gb50010("6.2.5, 6.2.8, Table 6.2.15", "Extra eccentricity, stress of the far bars and stability factor."),
        ),
        related=(
            "mechanical/R-8503",
            "mechanical/R-8501",
            "mechanical/R-4105",
            "mechanical/R-2001",
        ),
        formula=_formula,
    )
)
