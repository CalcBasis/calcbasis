"""mechanical/F-4110 — pressure on the rod side of a cylinder with a throttled or closed outlet."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, pressure
from ._oil import positive
from .f3006_cylinder_bore import NPTEL_CIRCUITS

CALC_ID = "mechanical/F-4110"

PMT_INTENSIFICATION = Source(
    title="Pressure intensification in hydraulic cylinders",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics-at-work/article/21886574/"
    "pressure-intensification-in-hydraulic-cylinders",
    note="Read for the example: 3000 psi on the piston side gives 6000 psi on a rod side with half the area.",
)


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    push = v["piston_side_pressure"] * a1 - 100.0 * v["load"]
    if push < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load holds the piston back, so there is no pressure on the rod side: the piston side "
            f"gives {v['piston_side_pressure'] * a1 / 100.0:.4g} kN against {v['load']:.4g} kN. No result is returned.",
            hint="A load that pulls the rod out is negative.",
        )
    rod_side = push / a2
    rated = v["rated_pressure"]
    if rated is not None and rod_side > rated:
        ctx.warn(
            "rod_side_overpressure",
            f"The rod side reaches {rod_side:.4g} bar, above the rated {rated:.4g} bar. Seals, gland, hoses and "
            "fittings on that side see this pressure; protect it with a relief valve or throttle the inlet instead.",
        )
    out = {"rod_side_pressure": rod_side, "area_ratio": a1 / a2}
    if v["piston_side_pressure"] > 0.0:
        out["pressure_ratio"] = rod_side / v["piston_side_pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure intensification on the rod side of a cylinder",
        version="1.0.0",
        summary=(
            "Pressure p_2 = (p_1·A_1 − F)/A_2 in the rod side of a hydraulic cylinder whose outlet is throttled or "
            "closed: meter-out control, a counterbalance valve or a blocked line. A load that pulls the rod out "
            "raises it further."
        ),
        keywords=(
            "pressure intensification",
            "rod side pressure",
            "meter-out",
            "blocked port",
            "counterbalance valve",
            "overrunning load",
            "cylinder overpressure",
            "有杆腔增压",
            "压力放大",
            "出口节流",
            "回油节流",
            "平衡阀",
            "负载保持",
        ),
        inputs=(
            BORE,
            ROD,
            pressure("piston_side_pressure", "Gauge pressure on the piston side.", "p_1"),
            Param(
                "load",
                "Force on the rod: positive when it holds the piston back, negative when it pulls the rod out.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="no load on the rod, for example an empty stroke",
            ),
            positive(
                "rated_pressure",
                "Pressure the rod side and its lines are rated for, for a check.",
                "bar",
                "p_r",
                required=False,
            ),
        ),
        outputs=(
            Output("rod_side_pressure", "Pressure in the rod side.", "bar", "p_2"),
            Output("area_ratio", "Piston area over annulus area.", "1", "φ"),
            Output("pressure_ratio", "Rod-side pressure over piston-side pressure.", "1", "k_p"),
        ),
        formulas=("φ = A_1/A_2 = D²/(D² − d²)", "p_2 = (p_1·A_1 − F)/A_2", "k_p = p_2/p_1"),
        assumptions=("Standstill or steady motion without friction; friction would lower the pressure a little.",),
        limitations=("Pressure peaks when a moving load is stopped are not included.",),
        checks=(ROD_FITS,),
        sources=(MECHANICS, NPTEL_CIRCUITS, PMT_INTENSIFICATION),
        related=("mechanical/F-3001", "mechanical/F-4109", "mechanical/F-3002"),
        formula=_formula,
    )
)
