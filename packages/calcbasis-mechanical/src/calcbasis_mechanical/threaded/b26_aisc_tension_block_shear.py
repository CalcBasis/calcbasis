"""mechanical/B-26 — tension member at bolt holes to AISC 360: yielding, rupture and block shear."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._aisc import DESIGN_BASIS, available

AISC_360_TENSION = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter D (tension members) and "
    "section J4 (affected elements of members and connecting elements)",
    publisher="AISC",
    license_status="method_cited",
    note="Tensile yielding, tensile rupture and block shear strength. Method cited; text and tables not reproduced.",
)


def _formula(v, ctx):
    basis = v["design_basis"]
    a_g, a_n, u = v["gross_area"], v["net_area"], v["shear_lag_factor"]
    f_y, f_u = v["yield_strength"], v["tensile_strength"]
    block = [v["gross_shear_area"], v["net_shear_area"], v["net_tension_area"]]
    given = [x is not None for x in block]
    problems = []
    if a_n > a_g:
        problems.append("net_area is larger than gross_area")
    if f_u < f_y:
        problems.append("tensile_strength is lower than yield_strength")
    if any(given) and not all(given):
        problems.append("gross_shear_area, net_shear_area and net_tension_area must be given together")
    if all(given) and block[1] > block[0]:
        problems.append("net_shear_area is larger than gross_shear_area")
    if problems:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-26 does not apply to these inputs: " + "; ".join(problems) + ". No result is returned.",
            hint="Net areas are gross areas minus the holes. For block shear give all three areas of the block.",
            details={"violations": problems},
        )
    effective = a_n * u
    yielding = available(f_y * a_g, basis, 0.90, 1.67)
    rupture = available(f_u * effective, basis)
    out = {
        "yielding_strength": yielding,
        "rupture_strength": rupture,
        "effective_net_area": effective,
    }
    governing = min(yielding, rupture)
    if all(given):
        a_gv, a_nv, a_nt = block
        tension_part = v["tension_stress_factor"] * f_u * a_nt
        nominal = min(0.60 * f_u * a_nv, 0.60 * f_y * a_gv) + tension_part
        out["block_shear_strength"] = available(nominal, basis)
        governing = min(governing, out["block_shear_strength"])
    out["available_strength"] = governing
    if v["tension_force"] is not None:
        out["utilization"] = v["tension_force"] / governing
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The utilization is {out['utilization']:.2f}: the member does not carry the tension given.",
            )
    return out


_AREA = dict(unit="mm**2", hard_min=0.0, hard_min_exclusive=True)
_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True, soft_min=200.0, soft_max=1000.0)

register(
    Calculation(
        id="mechanical/B-26",
        name="Tensile yielding, rupture and block shear (AISC 360)",
        version="1.0.0",
        summary=(
            "Available tensile strength of a member or connecting plate at bolt holes to AISC 360, in LRFD or "
            "ASD: yielding of the gross section, rupture of the effective net section (net area times the shear "
            "lag factor U), and block shear rupture of the bolt group. The areas are inputs. Returns each "
            "strength, the governing one and the utilization."
        ),
        keywords=(
            "AISC 360",
            "D2",
            "D3",
            "J4.3",
            "tensile yielding",
            "tensile rupture",
            "block shear",
            "net area",
            "effective net area",
            "shear lag",
            "LRFD",
            "ASD",
            "净截面",
            "块状剪切",
            "美标",
        ),  # fmt: skip
        inputs=(
            Param("gross_area", "Gross area of the member.", symbol="A_g", **_AREA),
            Param("net_area", "Net area at the holes.", symbol="A_n", **_AREA),
            Param("yield_strength", "Specified minimum yield stress.", symbol="F_y", **_STRENGTH),
            Param("tensile_strength", "Specified minimum tensile strength.", symbol="F_u", **_STRENGTH),
            DESIGN_BASIS,
            Param(
                "shear_lag_factor",
                "Shear lag factor U; below 1 when only part of the cross-section is connected.",
                symbol="U",
                default=1.0,
                default_reason="Every element of the cross-section is connected, as in a flat plate.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "gross_shear_area",
                "Block shear: gross area of the shear face or faces. Optional; give all three block areas together.",
                symbol="A_gv",
                required=False,
                **_AREA,
            ),
            Param(
                "net_shear_area",
                "Block shear: net area of the shear face or faces.",
                symbol="A_nv",
                required=False,
                **_AREA,
            ),
            Param(
                "net_tension_area", "Block shear: net area of the tension face.", symbol="A_nt", required=False, **_AREA
            ),
            Param(
                "tension_stress_factor",
                "U_bs: 1.0 when the tension stress on the block is uniform, 0.5 when it "
                "is not (for example several rows of bolts at a coped beam end).",
                symbol="U_bs",
                default=0.5,
                default_reason="The lower strength; state 1.0 when the tension stress is uniform.",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param("tension_force", "Required tensile strength.", unit="N", symbol="P", required=False, hard_min=0.0),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "Lowest of the strengths calculated, φ·R_n or R_n/Ω.", "N"),
            Output("utilization", "tension_force / available_strength (when the force is given).", "1"),
            Output("yielding_strength", "Tensile yielding of the gross section.", "N"),
            Output("rupture_strength", "Tensile rupture of the effective net section.", "N"),
            Output("block_shear_strength", "Block shear rupture (when the block areas are given).", "N"),
            Output("effective_net_area", "A_e = A_n · U.", "mm**2", "A_e", intermediate=True),
        ),
        formulas=(
            "yielding: P_n = F_y · A_g,   φ = 0.90 (LRFD),   Ω = 1.67 (ASD)",
            "rupture: P_n = F_u · A_e,   A_e = A_n · U,   φ = 0.75,   Ω = 2.00",
            "block shear: R_n = 0.60 · F_u · A_nv + U_bs · F_u · A_nt ≤ 0.60 · F_y · A_gv + U_bs · F_u · A_nt,   "
            "φ = 0.75,   Ω = 2.00",
        ),
        assumptions=("The areas given describe the critical failure line and block.",),
        limitations=(
            "The areas and U are not derived from the hole pattern or the section shape.",
            "The cap on the net area of bolted splice plates (0.85 of the gross area) is not applied.",
            "Slenderness of the tension member is not checked.",
        ),
        sources=(AISC_360_TENSION,),
        related=("mechanical/B-22", "mechanical/B-23", "mechanical/B-25"),
        formula=_formula,
    )
)
