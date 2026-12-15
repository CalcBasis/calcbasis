"""mechanical/B-25 — tension member at bolt holes to Eurocode 3: gross and net section, block tearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .b18_tension_shear import EN_1993_1_8

EN_1993_1_1 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — Part 1-1: General rules and rules for buildings "
    "(tension resistance of cross-sections)",
    publisher="CEN",
    license_status="method_cited",
    note="Plastic resistance of the gross section and ultimate resistance of the net section. Method cited; "
    "standard text not reproduced.",
)


def _formula(v, ctx):
    gross, net = v["gross_area"], v["net_area"]
    f_y, f_u = v["yield_strength"], v["ultimate_strength"]
    g0, g2 = v["partial_factor_m0"], v["partial_factor_m2"]
    a_nt, a_nv = v["net_tension_area"], v["net_shear_area"]
    problems = []
    if net > gross:
        problems.append("net_area is larger than gross_area")
    if f_u < f_y:
        problems.append("ultimate_strength is lower than yield_strength")
    if (a_nt is None) != (a_nv is None):
        problems.append("net_tension_area and net_shear_area must be given together")
    if problems:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-25 does not apply to these inputs: " + "; ".join(problems) + ". No result is returned.",
            hint="The net area is the gross area minus the holes. For block tearing give both areas of the block.",
            details={"violations": problems},
        )
    plastic = gross * f_y / g0
    ultimate = 0.9 * net * f_u / g2
    out = {
        "plastic_resistance": plastic,
        "net_section_resistance": ultimate,
        "tension_resistance": min(plastic, ultimate),
    }
    governing = out["tension_resistance"]
    if a_nt is not None:
        factor = 1.0 if v["block_loading"] == "concentric" else 0.5
        block = factor * f_u * a_nt / g2 + f_y * a_nv / (math.sqrt(3.0) * g0)
        out["block_tearing_resistance"] = block
        governing = min(governing, block)
    out["design_resistance"] = governing
    if v["tension_force"] is not None:
        out["utilization"] = v["tension_force"] / governing
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The utilization is {out['utilization']:.2f}: the member does not carry the tension given.",
            )
    return out


_AREA = dict(unit="mm**2", hard_min=0.0, hard_min_exclusive=True)
_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True, soft_min=200.0, soft_max=1000.0)

register(
    Calculation(
        id="mechanical/B-25",
        name="Net section and block tearing at bolt holes (EN 1993)",
        version="1.0.0",
        summary=(
            "Design tension resistance of a plate or member weakened by bolt holes, to Eurocode 3: yielding of "
            "the gross section, fracture of the net section, and block tearing of a bolt group (the block of "
            "material bounded by a tension face and a shear face along the holes), for a concentric or an "
            "eccentric bolt group. The areas are inputs: net area = gross area minus the holes on the failure "
            "line. Returns each resistance, the governing one and the utilization."
        ),
        keywords=(
            "net section",
            "net area",
            "block tearing",
            "block shear",
            "tension member",
            "EN 1993-1-1",
            "EN 1993-1-8",
            "Eurocode 3",
            "gusset plate",
            "净截面",
            "块状撕裂",
            "欧标",
        ),  # fmt: skip
        inputs=(
            Param("gross_area", "Gross cross-section area.", symbol="A", **_AREA),
            Param(
                "net_area",
                "Net cross-section area at the holes (gross area minus the holes on the critical "
                "line, with the stagger allowance where holes are staggered).",
                symbol="A_net",
                **_AREA,
            ),
            Param("yield_strength", "Yield strength of the member.", symbol="f_y", **_STRENGTH),
            Param("ultimate_strength", "Ultimate tensile strength of the member.", symbol="f_u", **_STRENGTH),
            Param(
                "net_tension_area",
                "Block tearing: net area of the face in tension. Optional; give it together with net_shear_area.",
                symbol="A_nt",
                required=False,
                **_AREA,
            ),
            Param(
                "net_shear_area",
                "Block tearing: net area of the face or faces in shear.",
                symbol="A_nv",
                required=False,
                **_AREA,
            ),
            Param(
                "block_loading",
                "concentric: symmetric bolt group loaded through its centre. eccentric: the load is eccentric to "
                "the bolt group, which halves the tension-face term.",
                kind="choice",
                choices=("concentric", "eccentric"),
                default="eccentric",
                default_reason="The lower block tearing resistance; state concentric when the group is symmetric "
                "and loaded through its centre.",
            ),
            Param(
                "partial_factor_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="Recommended value of EN 1993-1-1; the National Annex may set another.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "partial_factor_m2",
                "Partial factor γ_M2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-1; the National Annex may set another.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "tension_force",
                "Design tension force in the member.",
                unit="N",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("design_resistance", "Lowest of the resistances calculated.", "N"),
            Output("utilization", "tension_force / design_resistance (when the force is given).", "1"),
            Output("tension_resistance", "N_t,Rd: lower of the plastic and the net section resistance.", "N"),
            Output("plastic_resistance", "N_pl,Rd of the gross section.", "N"),
            Output("net_section_resistance", "N_u,Rd of the net section.", "N"),
            Output("block_tearing_resistance", "V_eff,Rd of the block (when its areas are given).", "N"),
        ),
        formulas=(
            "N_pl,Rd = A · f_y / γ_M0",
            "N_u,Rd = 0.9 · A_net · f_u / γ_M2",
            "V_eff,1,Rd = f_u · A_nt / γ_M2 + f_y · A_nv / (√3 · γ_M0)   (concentric bolt group)",
            "V_eff,2,Rd = 0.5 · f_u · A_nt / γ_M2 + f_y · A_nv / (√3 · γ_M0)   (eccentric bolt group)",
        ),
        assumptions=(
            "Category A to C connection in an ordinary member; the areas given describe the critical failure line.",
        ),
        limitations=(
            "The areas are not derived from the hole pattern; staggered holes need the stagger rule applied by the "
            "user.",
            "Angles connected by one leg have their own reduced net section rule, which is not applied.",
            "Slip-resistant connections at ultimate (category C) limit the net section to yield; not applied.",
        ),
        sources=(EN_1993_1_1, EN_1993_1_8),
        related=("mechanical/B-19", "mechanical/B-21", "mechanical/B-26"),
        formula=_formula,
    )
)
