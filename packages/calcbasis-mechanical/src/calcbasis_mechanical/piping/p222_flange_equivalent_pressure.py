"""mechanical/P-222 — equivalent pressure of external loads on a flanged joint."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-222"

KELLOGG = Source(
    title="The M. W. Kellogg Company, Design of Piping Systems: equivalent pressure method for flange loads",
    license_status="method_cited",
    note="P_eq = 16·M/(π·G³) + 4·F/(π·G²): the bending moment and axial tension are replaced by the internal "
    "pressure that would put the same peak load per unit length on the gasket circle of diameter G. The sum "
    "P + P_eq is compared with the pressure rating of the flange. Quoted from general knowledge of the "
    "method, not read. The method is known to be conservative; ASME Section III NC-3658 and ASME Section "
    "VIII Code Case 2901 give less conservative rules.",
)
DERIVATION = Source(
    title="Line load on the gasket circle from a moment and an axial force",
    license_status="own_derivation",
    note="A moment M gives a peak line load 4·M/(π·G²) on a circle of diameter G, an axial force F gives "
    "F/(π·G), and pressure gives P·G/4. Equating the line loads gives the two terms.",
)


def _formula(v, ctx):
    g = v["gasket_diameter"]
    p_m = 16.0 * v["bending_moment"] * 1e3 / (math.pi * g**3)
    p_f = 4.0 * v["axial_force"] / (math.pi * g**2)
    total = v["design_pressure"] + p_m + p_f
    out = {
        "total_equivalent_pressure": total,
        "equivalent_pressure": p_m + p_f,
        "moment_pressure": p_m,
        "force_pressure": p_f,
    }
    rating = v["flange_rating"]
    if rating is not None:
        out["rating_ratio"] = total / rating
        if total > rating:
            ctx.warn(
                "exceeds_flange_rating",
                f"The total equivalent pressure ({total:.2f} MPa) is above the flange rating ({rating:.2f} MPa). "
                "The method is conservative: before changing the flange class, consider a less conservative "
                "check or a detailed flange calculation.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flange external loads by equivalent pressure",
        version="1.0.0",
        summary=(
            "Kellogg equivalent pressure method for a flanged joint under piping loads: the bending moment "
            "and axial tension are converted to an equivalent pressure 16·M/(π·G³) + 4·F/(π·G²), added to the "
            "design pressure and compared with the flange pressure-temperature rating."
        ),
        keywords=(
            "equivalent pressure method",
            "Kellogg flange check",
            "flange leakage external moment",
            "flange bending moment",
            "piping loads on flange",
            "法兰外载当量压力",
            "法兰泄漏校核",
            "当量压力法",
        ),
        inputs=(
            Param("design_pressure", "Internal design gauge pressure.", unit="MPa", symbol="P", hard_min=0.0),
            Param(
                "bending_moment",
                "Resultant bending moment on the joint from the pipe stress analysis.",
                unit="N*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Axial tensile force on the joint, without the pressure end load. Give 0 for compression or "
                "none; there is no default.",
                unit="N",
                symbol="F",
                hard_min=0.0,
            ),
            Param(
                "gasket_diameter",
                "Diameter G at the gasket load reaction: about the mean gasket diameter for narrow gaskets, "
                "or the ring pitch diameter for ring joints.",
                unit="mm",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_rating",
                "Pressure rating of the flange at the design temperature (mechanical/P-113). Optional: when "
                "given, the ratio to it is returned.",
                unit="MPa",
                symbol="P_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_equivalent_pressure", "Design pressure plus equivalent pressure.", "MPa", "P_tot"),
            Output("rating_ratio", "Total equivalent pressure divided by the flange rating.", "", "U"),
            Output("equivalent_pressure", "Equivalent pressure of the external loads.", "MPa", "P_eq"),
            Output("moment_pressure", "Part from the bending moment.", "MPa", "P_M", intermediate=True),
            Output("force_pressure", "Part from the axial force.", "MPa", "P_F", intermediate=True),
        ),
        formulas=(
            "P_eq = 16·M/(π·G³) + 4·F/(π·G²)",
            "P_tot = P + P_eq",
            "U = P_tot/P_r",
        ),
        assumptions=(
            "The loads are carried as a line load on the gasket reaction circle of diameter G.",
            "Compressive axial force is not credited; torsion and shear are ignored.",
            "The flange rating is the limit; bolt and gasket stresses are not evaluated.",
        ),
        limitations=(
            "This is a screening check and usually conservative, markedly so for large moments on small "
            "flanges. A failed check is not proof of leakage.",
            "It says nothing about bolt preload, gasket seating or flange rotation; use a flange design "
            "method (ASME Section VIII Appendix 2, EN 1591-1) for those.",
            "Some owners allow P_tot up to a multiple of the rating for occasional loads; that is a project "
            "decision and not built in.",
        ),
        sources=(KELLOGG, DERIVATION),
        related=("mechanical/P-113", "mechanical/P-606", "mechanical/P-605"),
        formula=_formula,
    )
)
