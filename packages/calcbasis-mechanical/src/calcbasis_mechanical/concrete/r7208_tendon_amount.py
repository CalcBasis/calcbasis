"""mechanical/R-7208 — First estimate of the number of tendons (JGJ 92)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE_GRADE,
)
from ._beam import cube as cube_of
from ._prestress import (
    CONTROL,
    SCOPE,
    interpolate,
    jgj92,
    need_together,
)

CALC_ID = "mechanical/R-7208"
# allowed nominal tension for C40 and from C50 on (Table A.0.3-1)
NOMINAL = {"0.10": (4.1, 4.8), "0.15": (4.5, 5.3), "0.20": (5.0, 5.8)}
PLACE = {"simple": 1.0, "support": 0.9, "midspan": 1.2}


def _formula(v, ctx):
    area, modulus = v["section_area"], v["section_modulus"]
    factor = PLACE[v["place"]]
    loss = v["loss_share"]
    if loss is None:
        loss = 20.0 if v["member"] == "slab" else 30.0
    stress = v["control_stress"] * (1.0 - loss / 100.0)
    limit = v["stress_limit"]
    if v["crack_width"] != "own":
        if limit is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stress_limit and crack_width exclude each other.",
                hint="Set crack_width to own, or leave stress_limit out.",
            )
        grade = cube_of(v["concrete"])
        if grade < 40.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table of nominal tension starts at C40.",
                hint="Use stronger concrete or your own stress_limit.",
            )
        base = NOMINAL[v["crack_width"]][1 if grade >= 50.0 else 0]
        size = interpolate(((400.0, 1.0), (600.0, 0.9), (800.0, 0.8), (1000.0, 0.7)), v["height"])
        limit = min(base * size + 3.0 * v["extra_bars"], grade / 4.0)
    elif limit is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: crack_width own needs stress_limit.",
            hint="0 for no tension, or f_tk for crack class two.",
        )
    spread = 1.0 / area + v["eccentricity"] / modulus

    def force(moment, allowed):
        return max((factor * moment * 1e6 / modulus - allowed) / spread, 0.0)

    first = force(v["moment"], limit)
    result = {"characteristic_force": first / 1e3, "used_limit": limit}
    needed = first
    if need_together(
        CALC_ID,
        "Both belong to the quasi-permanent load.",
        quasi_moment=v["quasi_moment"],
        quasi_limit=v["quasi_limit"],
    ):
        second = force(v["quasi_moment"], v["quasi_limit"])
        result["quasi_force"] = second / 1e3
        needed = max(needed, second)
    if v["balanced_load"] is not None:
        if v["span"] is None or v["sag"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: load balancing needs span and sag.",
                hint="sag is the drop of the parabola below the line between its ends.",
            )
        third = v["balanced_load"] * v["span"] ** 2 / (8.0 * v["sag"] / 1e3) * 1e3
        result["balancing_force"] = third / 1e3
        result["balancing_area"] = third / stress
    result.update(
        {
            "needed_force": needed / 1e3,
            "tendon_area": needed / stress,
            "effective_stress": stress,
            "mean_pressure": needed / area,
        }
    )
    if v["strand_area"] is not None:
        result["strands"] = math.ceil(needed / stress / v["strand_area"] * (1.0 - 1e-9))
    if v["member"] == "slab" and not 1.0 * (1.0 - 1e-9) <= needed / area <= 3.5 * (1.0 + 1e-9):
        ctx.warn("mean_pressure", "The mean pressure in a flat slab should lie between 1.0 and 3.5 MPa (5.1.3).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="First estimate of the number of tendons (JGJ 92)",
        version="1.0.0",
        summary="First estimate of the tendon area from the tension that the concrete may show under service loads, to JGJ 92, Annex A, and from the load that the tendons should balance.",
        keywords=(
            "tendon area",
            "preliminary design",
            "load balancing",
            "nominal tensile stress",
            "unbonded tendon",
            "JGJ 92",
            "预应力筋估算",
            "名义拉应力",
            "荷载平衡法",
            "无粘结预应力",
            "初步设计",
        ),
        inputs=(
            Param(
                "member",
                "It sets the first guess of the losses: 20 % for slabs, 30 % for beams.",
                kind="choice",
                choices=("beam", "slab"),
            ),
            Param(
                "place",
                "simple: simple beams and slabs, factor 1.0. support: over an inner support, 0.9. midspan: in the span of a continuous member, 1.2.",
                kind="choice",
                choices=("simple", "support", "midspan"),
            ),
            not_negative(
                "moment",
                "Moment under the characteristic load. For a slab take a strip and its section.",
                "kN*m",
                "M_k",
            ),
            not_negative("quasi_moment", "Moment under the quasi-permanent load.", "kN*m", "M_q", False),
            positive("section_area", "Area of the section.", "mm**2", "A"),
            positive("section_modulus", "Section modulus for the pulled edge.", "mm**3", "W"),
            not_negative(
                "eccentricity", "Distance from the centroid to the tendons, towards the pulled edge.", "mm", "e_p"
            ),
            CONTROL,
            not_negative("loss_share", "Your own guess of all losses.", "percent", "p_l", False),
            Param(
                "crack_width",
                "own: use stress_limit. A number: crack width in mm of a class three beam, with the nominal tension of Annex A.",
                kind="choice",
                choices=("own", "0.10", "0.15", "0.20"),
            ),
            not_negative(
                "stress_limit",
                "Allowed tension under the characteristic load: 0 for class one, f_tk for class two.",
                "MPa",
                "σ_ctk",
                False,
            ),
            not_negative("quasi_limit", "Allowed tension under the quasi-permanent load.", "MPa", "σ_ctq", False),
            CONCRETE_GRADE,
            Param(
                "height",
                "Height of the section, for the table of nominal tension.",
                unit="mm",
                symbol="h",
                default=1000.0,
                default_reason="the smallest factor of the table",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero(
                "extra_bars",
                "Plain bars beyond their smallest area, over the area of concrete. Each 1 % adds 3 MPa.",
                "percent",
                "p_s",
                "only the smallest area",
            ),
            positive(
                "balanced_load",
                "Even load that the tendons should balance: the dead load, or with up to half of the live load.",
                "kN/m",
                "q_b",
                False,
            ),
            positive("span", "Span, or length of the parabola.", "m", "l", False),
            positive("sag", "Sag of the parabola.", "mm", "f", False),
            positive("strand_area", "Area of one strand, for example 140 mm² for 15.2 mm.", "mm**2", "A_1", False),
        ),
        outputs=(
            Output("tendon_area", "Needed area of tendons for the tension limits.", "mm**2", "A_p"),
            Output("needed_force", "Needed force after all losses.", "kN", "N_pe"),
            Output("characteristic_force", "Force for the characteristic load.", "kN", "N_pk"),
            Output("quasi_force", "Force for the quasi-permanent load.", "kN", "N_pq"),
            Output("used_limit", "Tension limit for the characteristic load.", "MPa", "σ_lim"),
            Output("effective_stress", "Guessed stress of the tendons after all losses.", "MPa", "σ_pe"),
            Output("mean_pressure", "Mean pressure of the prestress in the section.", "MPa", "σ_m"),
            Output("strands", "Number of strands for A_p.", "1", "n"),
            Output("balancing_force", "Force that balances q_b.", "kN", "N_b"),
            Output("balancing_area", "Area of tendons for load balancing.", "mm**2", "A_pb"),
        ),
        formulas=(
            "N_pk = (β·M_k/W − σ_lim)/(1/A + e_p/W)",
            "N_pq = (β·M_q/W − σ_ctq)/(1/A + e_p/W)",
            "N_pe = max(N_pk, N_pq, 0), A_p = N_pe/σ_pe",
            "σ_pe = (1 − p_l)·σ_con, p_l = 20 % for slabs, 30 % for beams if left out",
            "β = 1.0 simple, 0.9 over a support, 1.2 in the span of a continuous member",
            "Crack width given: σ_lim = k_h·σ_n + 3·p_s ≤ f_cu,k/4, σ_n = 4.1, 4.5, 5.0 MPa for C40 and 4.8, 5.3, 5.8 MPa from C50 on, for 0.10, 0.15, 0.20 mm",
            "k_h = 1.0, 0.9, 0.8, 0.7 for h = 400, 600, 800, 1000 mm, on lines between; else σ_lim = σ_ctk",
            "Load balancing: N_b = q_b·l²/(8·f), A_pb = N_b/σ_pe",
            "n = A_p/A_1 rounded up, σ_m = N_pe/A",
        ),
        assumptions=("The section is not cracked for the stresses, also where they stand for a crack width.",),
        limitations=(
            SCOPE,
            "A first guess for unbonded tendons in the early design. Then check strength, cracks and deflection with the real losses.",
            "The nominal tension needs the smallest plain bars of the standard (5.2.1). C45 takes the values of C40.",
            "The factor β for the secondary moment is a rough mean. Work out the real one with mechanical/R-7111.",
        ),
        sources=(
            jgj92("Annex A", "Estimate from the nominal tension."),
            jgj92("5.1.2, 5.1.3", "Balanced load and mean pressure in slabs."),
        ),
        related=(
            "mechanical/R-7013",
            "mechanical/R-7007",
            "mechanical/R-7102",
            "mechanical/R-7202",
        ),
        formula=_formula,
    )
)
