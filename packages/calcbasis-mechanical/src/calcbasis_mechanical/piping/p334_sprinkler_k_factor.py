"""mechanical/P-334 — sprinkler discharge from its K-factor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-334"

K_FACTOR = Source(
    title="Discharge of a sprinkler or nozzle from its K-factor",
    license_status="method_cited",
    note="A sprinkler discharges like an orifice, Q = K·√p, with the K-factor stated by the manufacturer in "
    "L/(min·bar^½) or gpm/psi^½ (1 gpm/psi^½ = 14.4163 L/(min·bar^½)). Fire sprinkler standards such as "
    "NFPA 13 and EN 12845 use this relation with a design density over a design area; the flow needed at "
    "a sprinkler is the density times its coverage area. The minimum operating pressure of 7 psi (0.48 bar) "
    "used for the warning is the commonly quoted NFPA 13 figure, from memory; the standards' text was not "
    "read.",
)

MIN_PRESSURE_BAR = 7.0 * 0.0689475729  # 7 psi in bar


def _formula(v, ctx):
    k = v["k_factor"]  # L/min/bar^0.5
    p_in, q_in = v["pressure"], v["flow"]
    density, area = v["design_density"], v["coverage_area"]
    by_density = density is not None or area is not None
    given = sum(x for x in (p_in is not None, q_in is not None, by_density))
    if given != 1:
        raise CalcError(
            "missing_input",
            "Give exactly one of: the pressure, the flow, or the design density with the coverage area.",
            hint="Pressure gives the flow; flow or density x area gives the pressure needed.",
        )
    out = {}
    if p_in is not None:
        q = k * math.sqrt(p_in)
        p = p_in
    else:
        if by_density:
            if density is None or area is None:
                raise CalcError(
                    "missing_input",
                    "The design density and the coverage area must be given together.",
                    hint="Flow needed = density (mm/min = L/min per m²) x coverage area (m²).",
                )
            q = density * area
            out["required_flow"] = q
        else:
            q = q_in
        p = (q / k) ** 2
    out["flow"] = q
    out["pressure"] = p
    if p < MIN_PRESSURE_BAR * (1.0 - 1e-9):
        ctx.warn(
            "below_minimum_pressure",
            f"The pressure at the sprinkler, {p:.3f} bar, is below the usual minimum operating pressure of "
            "0.48 bar (7 psi); use the higher of the two and recalculate the flow.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sprinkler flow and pressure from the K-factor",
        version="1.0.0",
        summary=(
            "Flow from a sprinkler or spray nozzle at a given pressure, Q = K·√p, or the pressure needed "
            "for a required flow, p = (Q/K)², where the required flow can be a design density times the "
            "coverage area. The starting point of a hydraulic calculation for a fire sprinkler system."
        ),
        keywords=(
            "sprinkler K-factor",
            "sprinkler flow",
            "fire sprinkler hydraulic calculation",
            "design density",
            "nozzle K factor",
            "喷头 K 系数",
            "消防喷淋水力计算",
            "喷水强度",
        ),
        inputs=(
            Param(
                "k_factor",
                "K-factor of the sprinkler from the manufacturer. Common nominal values: K80 (5.6 US), K115 "
                "(8.0 US), K160 (11.2 US) in L/(min·bar^½); a US K in gpm/psi^½ can be entered with that "
                "unit.",
                unit="L/min/bar**0.5",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=10.0,
                soft_max=500.0,
                range_reason="Sprinklers span about K20 to K400 in metric units.",
            ),
            Param(
                "pressure",
                "Gauge pressure at the sprinkler inlet.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Required flow from the sprinkler.",
                unit="L/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_density",
                "Design density (discharge per unit floor area) from the hazard classification.",
                unit="mm/min",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "coverage_area",
                "Floor area protected by the sprinkler (spacing along the branch x spacing between branches).",
                unit="m**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow", "Flow from the sprinkler.", "L/min", "Q"),
            Output("pressure", "Gauge pressure at the sprinkler.", "bar", "p"),
            Output("required_flow", "Density x coverage area.", "L/min", "Q_d", intermediate=True),
        ),
        formulas=("Q = K·√p", "p = (Q/K)²", "Q_d = d·A_s"),
        assumptions=(
            "The K-factor is constant over the working pressure range (orifice behaviour).",
            "The pressure is the gauge pressure at the sprinkler inlet; the pipe losses up to it are "
            "calculated separately (Hazen-Williams, P-307).",
        ),
        limitations=(
            "Does not choose the hazard class, design density, design area or number of sprinklers; take "
            "those from the applicable standard.",
            "The minimum pressure check uses one commonly quoted figure; listed sprinklers and standards can "
            "require more.",
        ),
        sources=(K_FACTOR,),
        related=("mechanical/P-307", "mechanical/P-314", "mechanical/P-335"),
        formula=_formula,
    )
)
