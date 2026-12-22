"""mechanical/V-1020 — cold forming strain (extreme fibre elongation) and the heat treatment threshold."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1020"

UCS79 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UCS-79(d) and Table UG-79-1: forming "
    "strain; bending geometry",
    license_status="method_cited",
    note="Extreme fibre elongation in percent: cylinders formed from plate ε = (50·t/R_f)·(1 - R_f/R_o); double "
    "curvature (heads) ε = (75·t/R_f)·(1 - R_f/R_o); pipe and tube bends ε = 100·r/R. R_f and R_o are the "
    "final and original mean radii (R_o infinite for flat plate). The cylinder expression follows from bending "
    "geometry (strain = half thickness times the change of curvature). For carbon and low-alloy steel, heat "
    "treatment after cold forming is required above 5 % when one of the listed conditions applies (lethal "
    "service, impact testing required, thickness over 16 mm before forming, thinning over 10 %, forming "
    "between 120 °C and 480 °C); otherwise up to 40 % is accepted for P-No. 1 Groups 1 and 2. The code text "
    "was not read; on 2026-12-22 the formulas, the 5 % and 40 % limits and the conditions were compared with a "
    "published description of UCS-79 (staticequipmentacademy.com) and with two calculation reports that print "
    "them, and agree. The limits for austenitic steels (UHA-44) are tabulated by grade and temperature and "
    "are not reproduced.",
)

SHAPES = ("cylinder", "double_curvature", "pipe_bend")


def _formula(v, ctx):
    shape = v["shape"]
    if shape == "pipe_bend":
        r, bend = v["pipe_outside_radius"], v["bend_radius"]
        if r is None or bend is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a pipe bend needs the pipe outside radius and the bend centreline radius.",
                hint="Give pipe_outside_radius and bend_radius.",
            )
        if bend <= r:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bend radius must be larger than the pipe radius.",
                hint="bend_radius is measured to the pipe centreline.",
            )
        strain = 100.0 * r / bend
    else:
        t, final = v["thickness"], v["final_radius"]
        if t is None or final is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a formed plate needs its thickness and final mean radius.",
                hint="Give thickness and final_radius.",
            )
        original = v["original_radius"]
        if original is not None and original <= final:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the original radius must be larger than the final radius.",
                hint="Leave original_radius out for flat plate.",
            )
        change = 1.0 if original is None else 1.0 - final / original
        strain = (50.0 if shape == "cylinder" else 75.0) * t / final * change
    limit = v["strain_limit"]
    out = {"forming_strain": strain, "strain_ratio": strain / limit}
    if shape != "pipe_bend":
        out["radius_for_limit"] = (50.0 if shape == "cylinder" else 75.0) * v["thickness"] / limit
    if strain > limit * (1.0 + 1.0e-9):
        ctx.warn(
            "strain_above_limit",
            f"The forming strain of {strain:.2f} % is above {limit:.1f} %: check whether heat treatment after "
            "forming is required.",
        )
    return out


def _mm(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Cold forming strain and heat treatment threshold (UCS-79)",
        version="1.0.0",
        summary=(
            "Extreme fibre elongation from cold forming a shell course, a head or a pipe bend by the ASME VIII-1 "
            "formulas, compared with the strain above which heat treatment after forming has to be considered."
        ),
        keywords=(
            "forming strain",
            "fibre elongation",
            "UCS-79",
            "cold forming",
            "heat treatment after forming",
            "冷成形变形率",
            "纤维伸长率",
            "成形后热处理",
        ),
        inputs=(
            Param(
                "shape", "Cylinder from plate, doubly curved part (head), or pipe bend.", kind="choice", choices=SHAPES
            ),
            _mm("thickness", "Plate thickness before forming (plate).", "t"),
            _mm("final_radius", "Mean radius after forming; for a head, the smallest mean radius (knuckle).", "R_f"),
            _mm("original_radius", "Mean radius before forming (optional; leave out for flat plate).", "R_o"),
            _mm("pipe_outside_radius", "Outside radius of the pipe or tube (bends).", "r"),
            _mm("bend_radius", "Bend radius to the pipe centreline (bends).", "R"),
            Param(
                "strain_limit",
                "Forming strain above which heat treatment is considered.",
                unit="percent",
                symbol="ε_lim",
                default=5.0,
                default_reason="5 % threshold of UCS-79(d) for carbon and low-alloy steel",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("forming_strain", "Extreme fibre elongation.", "percent", "ε_f"),
            Output("strain_ratio", "Forming strain over the limit.", "1", "ε_f/ε_lim"),
            Output("radius_for_limit", "Mean radius of flat plate formed just to the limit.", "mm", "R_lim"),
        ),
        formulas=(
            "ε_f = (50·t/R_f)·(1 - R_f/R_o) for cylinders",
            "ε_f = (75·t/R_f)·(1 - R_f/R_o) for double curvature",
            "ε_f = 100·r/R for pipe bends",
        ),
        assumptions=("The neutral surface stays at mid-thickness; R_o is infinite for flat plate.",),
        limitations=(
            "Whether heat treatment is required also depends on service, impact testing, thickness and forming "
            "temperature; the limit for austenitic and other alloys is set per grade.",
            "GB/T 150.4 and EN 13445-4 use the same geometry with their own limits; enter that limit.",
        ),
        sources=(UCS79,),
        related=("mechanical/V-1015", "mechanical/V-2212", "mechanical/V-1004"),
        formula=_formula,
    )
)
