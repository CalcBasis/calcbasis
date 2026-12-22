"""mechanical/V-4006 — minimum nozzle neck thickness (ASME VIII-1 UG-45)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-4006"

UG45 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-45: nozzle neck thickness",
    license_status="method_cited",
    note="The neck must be at least t_UG-45 = max(t_a, t_b). t_a is the thickness the neck needs for pressure and "
    "the other loadings, plus corrosion allowance. t_b = min(t_b3, max(t_b1, t_b2)): t_b1 is the thickness "
    "required for internal pressure of the shell or head where the nozzle is attached, taken with a joint "
    "efficiency of 1, plus corrosion allowance and not less than the general minimum of UG-16(b) (1.5 mm); "
    "t_b2 is the same for external pressure used as an equivalent internal pressure; t_b3 is the Table UG-45 "
    "value, which is the standard wall thickness of the pipe size less the 12.5 % mill tolerance, plus "
    "corrosion allowance. For access and inspection openings only t_a applies. The code text was not read; on "
    "2026-12-22 the rule was compared with two secondary sources, a design guide (kezareng.com) that prints "
    "t_a, t_b1, t_b2, t_b3 and their combination, and a fabricator's calculation report, and agrees. The table "
    "is not reproduced: the standard wall thickness of the pipe size is an input (P-101 gives it).",
)

KINDS = ("nozzle", "access_or_inspection_opening")
UG16_MINIMUM = 1.5


def _formula(v, ctx):
    ca = v["corrosion_allowance"]
    t_a = v["neck_required_thickness"] + ca
    out = {"neck_pressure_thickness": t_a}
    if v["opening_kind"] == "nozzle":
        internal, external, standard = (
            v["shell_required_thickness_internal"],
            v["shell_required_thickness_external"],
            v["standard_wall_thickness"],
        )
        if standard is None or (internal is None and external is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a nozzle needs the standard wall thickness of its pipe size and the required shell "
                "thickness for internal or external pressure (or both).",
                hint="Access and inspection openings need only neck_required_thickness.",
            )
        t_b1 = max(internal, UG16_MINIMUM) + ca if internal is not None else 0.0
        t_b2 = max(external, UG16_MINIMUM) + ca if external is not None else 0.0
        t_b3 = 0.875 * standard + ca
        t_b = min(t_b3, max(t_b1, t_b2))
        out.update({"shell_based_thickness": t_b, "standard_wall_limit": t_b3})
        if internal is not None:
            out["shell_internal_thickness"] = t_b1
        if external is not None:
            out["shell_external_thickness"] = t_b2
        minimum = max(t_a, t_b)
    else:
        minimum = t_a
    out["minimum_neck_thickness"] = minimum
    nominal = v["nominal_thickness"]
    if nominal is not None:
        available = nominal * (1.0 - v["undertolerance"])
        out["available_thickness"] = available
        out["thickness_ratio"] = available / minimum
        if available < minimum * (1.0 - 1.0e-9):
            ctx.warn(
                "neck_too_thin",
                f"The neck gives {available:.2f} mm after the mill tolerance, less than the {minimum:.2f} mm required.",
            )
    return out


def _thickness(name: str, text: str, symbol: str, required: bool = True, zero: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Minimum nozzle neck thickness (ASME VIII-1 UG-45)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a nozzle neck by ASME VIII-1 UG-45: the larger of the thickness for pressure "
            "and loads and the shell-based value, the latter capped by the standard wall of the pipe size less "
            "12.5 %, with a check of a chosen neck."
        ),
        keywords=(
            "nozzle neck thickness",
            "UG-45",
            "minimum nozzle thickness",
            "standard wall",
            "pipe schedule",
            "接管颈部最小厚度",
            "接管壁厚",
            "标准壁厚",
        ),
        inputs=(
            Param(
                "opening_kind",
                "Nozzle, or an opening used only for access or inspection.",
                kind="choice",
                choices=KINDS,
            ),
            _thickness(
                "neck_required_thickness",
                "Thickness the neck needs for pressure and other loads, without corrosion allowance (for "
                "example V-2002 on the neck).",
                "t_rn",
            ),
            _thickness("corrosion_allowance", "Corrosion allowance.", "c"),
            _thickness(
                "shell_required_thickness_internal",
                "Required thickness of the shell or head at the nozzle for internal pressure with E = 1, without "
                "corrosion allowance (optional).",
                "t_r",
                required=False,
            ),
            _thickness(
                "shell_required_thickness_external",
                "Thickness of the shell or head for the external pressure used as an internal pressure with "
                "E = 1, without corrosion allowance (optional).",
                "t_re",
                required=False,
            ),
            _thickness(
                "standard_wall_thickness",
                "Nominal standard-weight wall thickness of the nozzle's pipe size (nozzles only).",
                "t_std",
                required=False,
                zero=False,
            ),
            _thickness("nominal_thickness", "Nominal thickness of the chosen neck (optional).", "t_n", False, False),
            Param(
                "undertolerance",
                "Mill under-tolerance of the chosen neck as a fraction (0.125 for most pipe; 0 for plate or forging).",
                unit="1",
                symbol="u",
                default=0.125,
                default_reason="12.5 % under-tolerance of pipe to ASME B36.10M product specifications",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("minimum_neck_thickness", "Minimum neck thickness including corrosion allowance.", "mm", "t_UG45"),
            Output("thickness_ratio", "Available thickness over the minimum.", "1", "t_av/t_UG45"),
            Output("available_thickness", "Chosen neck after the mill tolerance.", "mm", "t_av"),
            Output("neck_pressure_thickness", "Thickness for pressure and loads plus corrosion.", "mm", "t_a"),
            Output("shell_based_thickness", "Shell-based value.", "mm", "t_b"),
            Output(
                "shell_internal_thickness", "From the shell under internal pressure.", "mm", "t_b1", intermediate=True
            ),
            Output(
                "shell_external_thickness", "From the shell under external pressure.", "mm", "t_b2", intermediate=True
            ),
            Output("standard_wall_limit", "Standard wall less 12.5 % plus corrosion.", "mm", "t_b3", intermediate=True),
        ),
        formulas=(
            "t_a = t_rn + c",
            "t_b1 = max(t_r, 1.5 mm) + c, t_b2 = max(t_re, 1.5 mm) + c, t_b3 = 0.875·t_std + c",
            "t_b = min(t_b3, max(t_b1, t_b2))",
            "t_UG45 = max(t_a, t_b); t_a alone for access and inspection openings",
        ),
        assumptions=("The required thicknesses come from the code formulas for the neck and for the shell or head.",),
        limitations=(
            "Reinforcement of the opening and weld sizes are separate checks.",
            "Standard-weight wall is 9.53 mm for NPS 12 and larger, so the cap stops growing with size.",
        ),
        sources=(UG45,),
        related=("mechanical/V-2002", "mechanical/V-2012", "mechanical/P-101"),
        formula=_formula,
    )
)
