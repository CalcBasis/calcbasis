"""mechanical/F-2005 — pump displacement for a wanted flow, and the drive power."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import CFI_FORMULAS, NPTEL_PUMPS, efficiency, pressure, speed
from ._oil import positive

CALC_ID = "mechanical/F-2005"

UFL_TRANSMISSION = Source(
    title="ABE 5152 lecture notes, chapter 6: hydrostatic transmissions",
    publisher="University of Florida, Agricultural and Biological Engineering",
    license_status="method_cited",
    url="https://abe.ufl.edu/faculty/tburks/Presentations/ABE5152/Ch.%206.pdf",
    note="Read for the flow and speed relations with volumetric efficiencies and the example of a pump and a motor of "
    "1.925 in³/rev at 2400 rpm.",
)


def _formula(v, ctx):
    n, eta_v, wanted = v["speed"], v["volumetric_efficiency"], v["flow"]
    need = 1000.0 * wanted / (n * eta_v)
    out = {"required_displacement": need}
    flow = wanted
    chosen = v["chosen_displacement"]
    if chosen is not None:
        flow = chosen * n * eta_v / 1000.0
        out["delivered_flow"] = flow
        out["flow_ratio"] = flow / wanted
        if chosen < need * (1.0 - 1e-9):
            ctx.warn(
                "pump_too_small",
                f"The chosen pump delivers {flow:.4g} L/min, less than the {wanted:.4g} L/min wanted. It needs at "
                f"least {need:.4g} cm³/rev at this speed.",
            )
    dp, eta_t = v["pressure_difference"], v["overall_efficiency"]
    if (dp is None) != (eta_t is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the drive power needs both pressure_difference and overall_efficiency.",
            hint="Give both, or leave both out when only the displacement is wanted.",
        )
    if dp is not None:
        if eta_t > eta_v * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the overall efficiency ({eta_t:g}) is above the volumetric efficiency ({eta_v:g}); it is "
                "that efficiency times the hydromechanical one and cannot be larger.",
                hint="Check that the two efficiencies were not swapped.",
            )
        out["drive_power"] = dp * flow / (600.0 * eta_t)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic pump size for a required flow",
        version="1.0.0",
        summary=(
            "Displacement V_g = Q/(n·η_v) a hydraulic pump needs for a wanted flow at the speed of its motor. With "
            "the displacement of a catalogue pump it returns the flow really delivered, and with pressure and "
            "overall efficiency the power of the drive motor."
        ),
        keywords=(
            "pump sizing",
            "pump selection",
            "required displacement",
            "pump displacement",
            "drive motor power",
            "液压泵选型",
            "泵排量选择",
            "驱动电机功率",
        ),
        inputs=(
            positive("flow", "Flow the system needs at the pump outlet.", "L/min", "Q"),
            speed("pump"),
            efficiency(
                "volumetric_efficiency", "Volumetric efficiency of the pump at the working pressure, data sheet.", "η_v"
            ),
            positive(
                "chosen_displacement",
                "Displacement of the pump taken from a catalogue, per revolution: 28 cm3/rev or 1.71 in3/rev.",
                "cm**3/rev",
                "V_c",
                required=False,
            ),
            pressure(
                "pressure_difference",
                "Pressure difference across the pump, for the drive power.",
                "Δp",
                required=False,
            ),
            efficiency(
                "overall_efficiency", "Overall efficiency of the pump, for the drive power.", "η_t", required=False
            ),
        ),
        outputs=(
            Output("required_displacement", "Smallest displacement that gives the flow.", "cm**3/rev", "V_g"),
            Output("delivered_flow", "Flow of the chosen pump.", "L/min", "Q_c"),
            Output("flow_ratio", "Flow of the chosen pump over the flow wanted.", "1", "k_Q"),
            Output("drive_power", "Shaft power, with the chosen pump when one is given.", "kW", "P_in"),
        ),
        formulas=(
            "V_g = Q/(n·η_v)",
            "Q_c = V_c·n·η_v, k_Q = Q_c/Q",
            "P_in = Δp·Q/η_t, with Q_c in place of Q when a pump is chosen",
        ),
        assumptions=(
            "The shaft speed is the speed under load; an induction motor turns slower than its no-load speed.",
        ),
        limitations=(
            "The motor needs its own reserve for starting, for the pressure peaks and for its service conditions.",
            "Suction conditions and the speed limits of the pump are not checked.",
        ),
        sources=(NPTEL_PUMPS, UFL_TRANSMISSION, CFI_FORMULAS),
        related=("mechanical/F-2001", "mechanical/F-2003", "mechanical/F-3003"),
        formula=_formula,
    )
)
