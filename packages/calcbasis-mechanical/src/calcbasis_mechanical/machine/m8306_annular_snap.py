"""mechanical/M-8306 — annular snap fit of a thin tube."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._snap import MU, SLOPE, slide, slope
from ._strength import optional

CALC_ID = "mechanical/M-8306"
SHELL = Source(
    title="Thin tube widened by a ring load",
    license_status="own_derivation",
    note="A thin tube behaves like a beam on an elastic bed of the stiffness E·t/r². A ring load q in the middle of a long tube gives the deflection "
    "q·β·r²/(2·E·t); the free end at the distance c adds the factor 1 + 2·D² + C² with D = e^(−βc)·cos βc and C = e^(−βc)·(cos βc − sin βc), "
    "which is 4 at the end itself.",
)


def _formula(v, ctx):
    d, wall, nu = v["joint_diameter"], v["wall_thickness"], v["poisson_ratio"]
    radius = (d + wall) / 2.0 if v["flexible_part"] == "hub" else (d - wall) / 2.0
    if radius <= 0.0 or wall > 0.5 * radius:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a wall of {wall:g} mm is not thin for this diameter.",
            hint="The theory of thin tubes is used up to a wall of half of the mean radius.",
        )
    if exactly_one(CALC_ID, v, "undercut", "allowable_strain") == "undercut":
        under = v["undercut"]
        strain = under / (2.0 * radius)
    else:
        strain = v["allowable_strain"] / 100.0
        under = 2.0 * radius * strain
    beta = (3.0 * (1.0 - nu**2)) ** 0.25 / math.sqrt(radius * wall)
    x = beta * v["end_distance"]
    fade = math.exp(-x)
    near = 1.0 + 2.0 * (fade * math.cos(x)) ** 2 + (fade * (math.cos(x) - math.sin(x))) ** 2
    line = 2.0 * v["secant_modulus"] * wall * (under / 2.0) / (beta * radius**2 * near)
    side = line * 2.0 * math.pi * radius
    out = {
        "strain": 100.0 * strain,
        "undercut_diameter": under,
        "side_force": side,
        "line_load": line,
        "end_factor": near,
        "reach": math.pi / beta,
    }
    into = slide(side, v["joining_angle"], v["friction"])
    if into is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the parts cannot be pushed together; the joining slope is too steep.",
            hint="Take a joining angle of 20 to 35 degrees.",
        )
    out["joining_force"] = into
    apart = slide(side, v["parting_angle"], v["friction"])
    out["locks"] = 1.0 if apart is None else 0.0
    if apart is not None:
        out["parting_force"] = apart
    if v["strain_limit"] is not None:
        out["utilization"] = 100.0 * out["strain"] / v["strain_limit"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("strain_too_high", "The ring is stretched too far. Make the undercut smaller or slit the ring.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Annular snap fit: strain, joining and parting force",
        version="1.0.0",
        summary="Strain of a tube, cap or pen clip that snaps over a ring-shaped bead, and the forces to join and part it, with the bead at the end of the "
        "tube or away from it.",
        keywords=(
            "annular snap fit",
            "ring snap joint",
            "bottle cap snap",
            "tube snap bead",
            "circular snap fit force",
            "lid snap on",
            "环形卡扣",
            "环形卡合",
            "圆周卡扣",
            "瓶盖扣合力",
            "笔帽卡合",
            "圆形倒扣",
        ),
        inputs=(
            Param(
                "flexible_part",
                "Part that gives way: hub (outer part, widened) or shaft (inner tube, narrowed). The other one is stiff.",
                kind="choice",
                symbol="part",
                choices=("hub", "shaft"),
            ),
            positive("joint_diameter", "Diameter at which both parts meet.", "mm", "d"),
            positive("wall_thickness", "Wall of the flexible part.", "mm", "t"),
            Param(
                "end_distance",
                "Distance of the bead from the open end of the flexible part.",
                unit="mm",
                symbol="c",
                default=0.0,
                default_reason="bead at the end",
                hard_min=0.0,
            ),
            optional("undercut", "Undercut on the diameter.", "mm", "y"),
            optional("allowable_strain", "Allowable strain, to find the undercut for it.", "percent", "ε_g"),
            optional("strain_limit", "Allowable strain, to judge a given undercut.", "percent", "ε_zul"),
            positive("secant_modulus", "Secant modulus of the plastic at this strain.", "MPa", "E_s"),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the plastic.",
                symbol="ν",
                default=0.38,
                default_reason="hard plastics",
                hard_min=0.0,
                hard_max=0.5,
            ),
            slope("joining_angle", "Angle of the slope that slides in, to the axis.", "α_1"),
            slope("parting_angle", "Angle of the slope that holds; 90 degrees does not open.", "α_2"),
            MU,
        ),
        outputs=(
            Output("strain", "Hoop strain while the bead passes.", "percent", "ε"),
            Output("undercut_diameter", "Undercut on the diameter.", "mm", "y_d"),
            Output("joining_force", "Force to push the parts together.", "N", "W_1"),
            Output("parting_force", "Force to pull them apart. Left out if the joint locks.", "N", "W_2"),
            Output("side_force", "Sum of the radial forces around the bead.", "N", "P"),
            Output("line_load", "Radial force per length of the bead.", "N/mm", "q"),
            Output("end_factor", "Give at the bead against that far from the end.", "1", "k"),
            Output("reach", "Length of the tube that is widened with the bead.", "mm", "l_w"),
            Output("locks", "1: the joint does not open by pulling. 0: it does.", "1", "r_l"),
            Output("utilization", "Strain over allowable strain.", "percent", "U"),
        ),
        formulas=(
            "hub: r = (d + t)/2; shaft: r = (d − t)/2",
            "ε = y_d/(2·r), β = [3·(1 − ν²)]^(1/4)/√(r·t), l_w = π/β",
            "k = 1 + 2·D² + C², D = e^(−βc)·cos βc, C = e^(−βc)·(cos βc − sin βc)",
            "q = E_s·t·y_d/(β·r²·k), P = 2·π·r·q",
            "W = P·(μ + tan α)/(1 − μ·tan α) with α_1 for W_1 and α_2 for W_2",
        ),
        assumptions=(
            "The wall is thin and even, and the other part is stiff.",
            "The ring is closed and touches the bead all around at the same time.",
        ),
        limitations=(
            "The bending stress along the wall beside the bead is not added to the strain.",
            "If the part is tilted on, only a part of the ring is widened at a time and the force is lower.",
            "Allowable strains depend on the plastic and on how often the joint is opened.",
        ),
        sources=(SHELL, SLOPE),
        related=("mechanical/M-8305", "mechanical/M-8307"),
        formula=_formula,
    )
)
