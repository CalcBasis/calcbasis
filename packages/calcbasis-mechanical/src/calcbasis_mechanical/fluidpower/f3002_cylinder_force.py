"""mechanical/F-3002 — push and pull force of a hydraulic cylinder, or the pressure a load needs."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BORE, CFI_FORMULAS, NPTEL_CYLINDERS, ROD, ROD_FITS, areas, efficiency, exactly_one, pressure

CALC_ID = "mechanical/F-3002"


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    back, eta = v["back_pressure"], v["cylinder_efficiency"]
    out = {"piston_area": a1, "annulus_area": a2}
    which = exactly_one(
        CALC_ID,
        v,
        ("working_pressure", "load"),
        "Give the working pressure to get the forces, or the load to get the pressure it needs.",
    )
    if which == "working_pressure":
        p = v["working_pressure"]
        push = (p * a1 - back * a2) / 100.0
        pull = (p * a2 - back * a1) / 100.0
        if push <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the back pressure ({back:g} bar) balances the working pressure ({p:g} bar); the "
                "cylinder does not extend. No result is returned.",
                hint="Give the pressure in the outlet side of the cylinder as back_pressure.",
            )
        out["push_force"] = push * eta
        if pull > 0.0:
            out["pull_force"] = pull * eta
        else:
            ctx.warn(
                "no_pull_force",
                f"With {back:g} bar on the piston side, {p:g} bar on the rod side gives no pulling force; only the "
                "pushing force is returned.",
            )
    else:
        force = 100.0 * v["load"] / eta
        out["push_pressure"] = (force + back * a2) / a1
        out["pull_pressure"] = (force + back * a1) / a2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder push and pull force from pressure",
        version="1.0.0",
        summary=(
            "Pushing force (p·A_1 − p_b·A_2)·η and pulling force (p·A_2 − p_b·A_1)·η of a single-rod hydraulic "
            "cylinder with working pressure p on one side and back pressure p_b on the other. Give a load instead "
            "of the pressure and it returns the pressure needed in each direction."
        ),
        keywords=(
            "hydraulic cylinder force",
            "cylinder thrust",
            "push force",
            "pull force",
            "cylinder tonnage",
            "back pressure",
            "required pressure",
            "液压缸推力",
            "液压缸拉力",
            "油缸推力",
            "背压",
        ),
        inputs=(
            BORE,
            ROD,
            pressure("working_pressure", "Gauge pressure on the driving side.", "p", required=False),
            Param(
                "load",
                "Force the cylinder has to overcome, when the pressure is wanted.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            pressure(
                "back_pressure",
                "Gauge pressure on the outlet side.",
                "p_b",
                default=0.0,
                default_reason="outlet side open to the tank; a return line, filter or flow control raises it",
            ),
            efficiency(
                "cylinder_efficiency",
                "Hydromechanical efficiency of the cylinder (friction of seals and guides).",
                "η",
                default=1.0,
                default_reason="theoretical force without friction; the NPTEL notes use 0.9 for a moving cylinder",
            ),
        ),
        outputs=(
            Output("push_force", "Pushing force (extending).", "kN", "F_1"),
            Output("pull_force", "Pulling force (retracting).", "kN", "F_2"),
            Output("push_pressure", "Pressure on the piston side to push the load.", "bar", "p_1"),
            Output("pull_pressure", "Pressure on the rod side to pull the load.", "bar", "p_2"),
            Output("piston_area", "Piston area.", "cm**2", "A_1", intermediate=True),
            Output("annulus_area", "Annulus area.", "cm**2", "A_2", intermediate=True),
        ),
        formulas=(
            "F_1 = (p·A_1 − p_b·A_2)·η",
            "F_2 = (p·A_2 − p_b·A_1)·η",
            "p_1 = (F/η + p_b·A_2)/A_1",
            "p_2 = (F/η + p_b·A_1)/A_2",
        ),
        assumptions=("Steady motion or standstill: the force to accelerate the load is part of the load.",),
        limitations=(
            "Strength of the cylinder and buckling of the rod are not checked.",
            "Single-rod, double-acting cylinders, not telescopic ones.",
        ),
        checks=(ROD_FITS,),
        sources=(NPTEL_CYLINDERS, CFI_FORMULAS),
        related=("mechanical/F-3001", "mechanical/F-3003", "mechanical/F-3005"),
        formula=_formula,
    )
)
