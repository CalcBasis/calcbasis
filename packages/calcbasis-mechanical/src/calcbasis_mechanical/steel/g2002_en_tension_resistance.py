"""mechanical/G-2002 — design tension resistance of a steel member, EN 1993-1-1 clause 6.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2002"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.3 (2005 edition)",
    note="Tension resistance as the smaller of the plastic resistance of the gross section A·f_y/γ_M0 and the "
    "ultimate resistance of the net section at fastener holes 0.9·A_net·f_u/γ_M2. Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    area, fy = v["area"], v["yield_strength"]
    a_net, fu = v["net_area"], v["ultimate_strength"]
    if (a_net is None) != (fu is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: net_area and ultimate_strength go together for the net-section check; one was given "
            "without the other.",
            hint="Give both for a member with fastener holes, or neither for a member without holes.",
        )
    plastic = area * fy / v["gamma_m0"] / 1000.0
    out = {"plastic_resistance": plastic, "tension_resistance": plastic}
    if a_net is not None:
        if a_net > area:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the net area ({a_net:g} mm²) is larger than the "
                f"gross area ({area:g} mm²). No result is returned.",
                hint="net_area is the gross area less the holes.",
            )
        if fu < fy:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the ultimate strength ({fu:g} MPa) is below the "
                f"yield strength ({fy:g} MPa). No result is returned.",
                hint="Check that the two strengths are not swapped.",
            )
        ultimate = 0.9 * a_net * fu / v["gamma_m2"] / 1000.0
        out["ultimate_resistance"] = ultimate
        out["tension_resistance"] = min(plastic, ultimate)
        if ultimate < plastic:
            ctx.warn(
                "net_section_governs",
                "The net section governs: the member fractures at the holes before the gross section yields, "
                "so it has little ductility. Where ductile behaviour is needed (capacity design), EN 1993-1-1 "
                "asks for N_pl,Rd not above N_u,Rd.",
            )
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / out["tension_resistance"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The design force is {out['utilization']:.2f} times the tension resistance.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tension resistance N_t,Rd (EN 1993-1-1)",
        version="1.0.0",
        summary=(
            "Design resistance of a steel member in axial tension by EN 1993-1-1 clause 6.2.3: the plastic "
            "resistance of the gross section A·f_y/γ_M0 and, where there are fastener holes, the ultimate "
            "resistance of the net section 0.9·A_net·f_u/γ_M2, with the smaller taken as N_t,Rd. It tells which "
            "of the two governs. Angles connected by one leg and slip-resistant connections at ultimate have "
            "their own rules in EN 1993-1-8."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "tension resistance",
            "tension member",
            "Npl,Rd",
            "Nu,Rd",
            "net section",
            "欧标",
            "受拉构件",
            "轴心受拉",
            "受拉承载力",
            "净截面",
            "毛截面屈服",
        ),
        inputs=(
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "yield_strength",
                "Yield strength f_y for the grade and thickness. No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_area",
                "Net area at the fastener holes. Optional: left out, the member has no holes and only the gross "
                "section is checked.",
                unit="mm**2",
                symbol="A_net",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ultimate_strength",
                "Ultimate tensile strength f_u. Needed with net_area.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0 for resistance of cross-sections.",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value of EN 1993-1-1 for buildings; the National Annex may set another",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "gamma_m2",
                "Partial factor γ_M2 for resistance of cross-sections in tension to fracture.",
                symbol="γ_M2",
                default=1.25,
                default_reason="recommended value of EN 1993-1-1 for buildings; the National Annex may set another",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "design_force",
                "Design axial tension N_Ed. Optional.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("tension_resistance", "Design tension resistance, the smaller of the two.", "kN", "N_t,Rd"),
            Output("plastic_resistance", "Plastic resistance of the gross section.", "kN", "N_pl,Rd"),
            Output("ultimate_resistance", "Ultimate resistance of the net section (when given).", "kN", "N_u,Rd"),
            Output("utilization", "N_Ed / N_t,Rd (when the force is given).", "1"),
        ),
        formulas=(
            "N_pl,Rd = A·f_y/γ_M0",
            "N_u,Rd = 0.9·A_net·f_u/γ_M2",
            "N_t,Rd = min(N_pl,Rd, N_u,Rd)",
        ),
        assumptions=("Concentric tension; the net area already allows for staggered holes where they occur.",),
        limitations=(
            "Not for angles connected by one leg or other unsymmetrically connected members (EN 1993-1-8 3.10.3).",
            "Not for category C slip-resistant connections, whose net-section resistance is A_net·f_y/γ_M0.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2003", "mechanical/G-2201", "mechanical/G-2202"),
        formula=_formula,
    )
)
