"""mechanical/M-1505 — solid circular plate under pressure and a central load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-1505"
KIRCHHOFF = Source(
    title="Bending of a thin circular plate (Kirchhoff)",
    license_status="own_derivation",
    note="With axial symmetry the plate equation is D_p·[(1/r)·(r·w')']' = q_r, the shear force per length. It is integrated twice for the "
    "part under the load and the ring around it; deflection, slope and radial moment are continuous where they meet.",
)


def _formula(v, ctx):
    a, t, nu = v["support_diameter"] / 2.0, v["thickness"], v["poisson_ratio"]
    q, force = v["pressure"], v["central_force"] * 1e3
    if q == 0.0 and force == 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the plate has no load.", hint="Give pressure, central_force or both."
        )
    c = a
    if force > 0.0:
        if v["load_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: load_diameter is needed for the central force.",
                hint="Give the diameter of the round area that the force presses on; at a point the stress would be endless.",
            )
        c = v["load_diameter"] / 2.0
        if c > a:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the loaded area is larger than the plate.",
                hint="load_diameter goes up to support_diameter.",
            )
    stiff = v["elastic_modulus"] * t**3 / (12.0 * (1.0 - nu**2))
    log, share = math.log(a / c), (c / a) ** 2
    unit = force / (4.0 * math.pi)
    clamped = v["edge"] == "clamped"
    if clamped:
        centre = q * a**2 * (1.0 + nu) / 16.0 + unit * (1.0 + nu) * (log + share / 4.0)
        edge = q * a**2 / 8.0 + unit * (1.0 - share / 2.0)
        sag = q * a**4 / (64.0 * stiff) + unit * (4.0 * a**2 - 4.0 * c**2 * log - 3.0 * c**2) / (16.0 * stiff)
        slope = 0.0
    else:
        centre = q * a**2 * (3.0 + nu) / 16.0 + unit * ((1.0 + nu) * log + 1.0 - (1.0 - nu) * share / 4.0)
        edge = 0.0
        sag = q * a**4 * (5.0 + nu) / (64.0 * stiff * (1.0 + nu)) + unit / (4.0 * stiff) * (
            (3.0 + nu) / (1.0 + nu) * a**2 - c**2 * log - (7.0 + 3.0 * nu) / (4.0 * (1.0 + nu)) * c**2
        )
        slope = (q * a**3 / 8.0 + unit * a * (1.0 - share / 2.0)) / (stiff * (1.0 + nu))
    top = max(centre, edge) * 6.0 / t**2
    total = q * math.pi * a**2 + force
    out = {
        "largest_stress": top,
        "centre_stress": 6.0 * centre / t**2,
        "deflection": sag,
        "deflection_ratio": sag / t,
        "support_force": total / 1e3,
        "support_line_load": total / (2.0 * math.pi * a),
        "plate_stiffness": stiff / 1e3,
    }
    if clamped:
        out["edge_stress"] = 6.0 * edge / t**2
    else:
        out["edge_slope"] = math.degrees(slope)
    if v["allowable_stress"] is not None:
        out["utilization"] = top / v["allowable_stress"]
        out["required_thickness"] = t * math.sqrt(out["utilization"])
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The largest stress is above the allowable stress.")
    if out["deflection_ratio"] > 0.5:
        ctx.warn(
            "large_deflection",
            "The plate sags by more than half of its thickness. It then also carries like a membrane, and the real deflection is smaller.",
        )
    if t > 0.2 * a:
        ctx.warn(
            "thick_plate", "The plate is thicker than a tenth of its diameter. Shear adds to the deflection shown here."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular plate: stress and deflection",
        version="1.0.0",
        summary="Bending stress, deflection and required thickness of a solid round plate such as a cover, with even pressure, a load on a "
        "round area in the middle or both, and a supported or clamped edge.",
        keywords=(
            "circular plate",
            "round plate deflection",
            "end cover stress",
            "plate with central load",
            "simply supported circular plate",
            "clamped circular plate",
            "圆板弯曲",
            "圆形平板应力",
            "端盖强度",
            "圆板挠度",
            "周边固支圆板",
        ),
        inputs=(
            positive("support_diameter", "Diameter of the circle on which the plate rests or is clamped.", "mm", "d_a"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            Param(
                "edge",
                "How the edge is held: supported can tilt, clamped cannot.",
                kind="choice",
                choices=("supported", "clamped"),
                default="supported",
                default_reason="gives the larger deflection",
            ),
            Param(
                "pressure",
                "Even pressure on the whole plate.",
                unit="MPa",
                symbol="q",
                default=0.0,
                default_reason="no pressure",
                hard_min=0.0,
            ),
            Param(
                "central_force",
                "Force in the middle, in the same direction as the pressure.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="no single force",
                hard_min=0.0,
            ),
            optional("load_diameter", "Diameter of the round area under the central force.", "mm", "d_c"),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("allowable_stress", "Allowable bending stress.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("largest_stress", "Largest bending stress of the plate.", "MPa", "σ_max"),
            Output("centre_stress", "Bending stress in the middle, the same in all directions.", "MPa", "σ_0"),
            Output("edge_stress", "Radial bending stress at the clamped edge.", "MPa", "σ_a"),
            Output("deflection", "Deflection in the middle.", "mm", "w_0"),
            Output("deflection_ratio", "Deflection over thickness.", "1", "w_t"),
            Output("edge_slope", "Tilt of the plate at the supported edge.", "deg", "θ_a"),
            Output("utilization", "Largest stress over allowable stress.", "1", "u"),
            Output("required_thickness", "Thickness for the allowable stress.", "mm", "t_req"),
            Output("support_force", "Force on the support.", "kN", "F_a"),
            Output("support_line_load", "Force on the support per length.", "N/mm", "n_a"),
            Output("plate_stiffness", "Bending stiffness of the plate.", "N*m", "D_p"),
        ),
        formulas=(
            "a = d_a/2, c = d_c/2, D_p = E·t³/(12·(1 − ν²)), λ = ln(a/c), ψ = c²/a²",
            "supported: M_0 = q·a²·(3 + ν)/16 + F/(4·π)·[(1 + ν)·λ + 1 − (1 − ν)·ψ/4]",
            "supported: w_F = F·[a²·(3 + ν)/(1 + ν) − c²·λ − c²·(7 + 3·ν)/(4·(1 + ν))]/(16·π·D_p)",
            "supported: w_0 = q·a⁴·(5 + ν)/(64·D_p·(1 + ν)) + w_F",
            "supported: θ_a = [q·a³/8 + F·a·(1 − ψ/2)/(4·π)]/(D_p·(1 + ν))",
            "clamped: M_0 = (1 + ν)·[q·a²/16 + F·(λ + ψ/4)/(4·π)], M_a = q·a²/8 + F·(1 − ψ/2)/(4·π)",
            "clamped: w_0 = q·a⁴/(64·D_p) + F·(4·a² − 4·c²·λ − 3·c²)/(64·π·D_p)",
            "σ_0 = 6·M_0/t², σ_a = 6·M_a/t², σ_max = max(σ_0, σ_a), t_req = t·√(σ_max/σ_zul)",
        ),
        assumptions=(
            "The plate is thin, flat, of even thickness and without holes.",
            "Deflections are small against the thickness and the material stays elastic.",
            "The edge is held evenly all around.",
        ),
        limitations=(
            "Real screwed covers lie between supported and clamped; calculate both.",
            "The prying of the screws of a cover with a gasket is not included.",
            "Covers of pressure vessels follow their code, for example mechanical/V-2302.",
        ),
        sources=(KIRCHHOFF,),
        related=("mechanical/V-2302", "mechanical/P-218", "mechanical/M-7311"),
        formula=_formula,
    )
)
