"""mechanical/G-6101 — flange forces of a moment connection from the beam end moment and axial force."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6101"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Resolution of a beam end moment and axial force into a flange force couple (statics)",
    license_status="own_derivation",
    note="The moment is carried as a couple of flange forces at the centroids of the force-carrying elements, "
    "P_f = M/d_m, with d_m = d − t_f for direct-welded or bolted flanges and d_m = d + t_p for flange plates on "
    "the outside of the flanges. The axial force is shared equally by the two flanges, ± N/2. The web is taken "
    "to carry the shear only. Derived from equilibrium; no code coefficient is involved.",
)


def flange_forces(moment: float, axial: float, arm: float) -> tuple[float, float]:
    """(tension flange force, compression flange force), both positive in their own sense; units of N or kN."""
    couple = moment / arm
    return couple + axial / 2.0, couple - axial / 2.0


def _formula(v, ctx):
    d, tf, tp = v["beam_depth"], v["flange_thickness"], v["flange_plate_thickness"]
    if tf >= d / 2:
        raise CalcError("invalid_value", "The flange thickness must be less than half the beam depth.",
                        hint="Check beam_depth and flange_thickness.")  # fmt: skip
    arm = d + tp if tp else d - tf
    m, n = abs(v["moment"]), v["axial_force"]
    tension, compression = flange_forces(m * 1e3, n, arm)  # kN·m → kN·mm
    if compression < 0:
        ctx.warn("both_flanges_in_tension", "The axial tension exceeds the moment couple: both flanges are in "
                 "tension; the 'compression' flange force is negative.")  # fmt: skip
    if tension < 0:
        ctx.warn("both_flanges_in_compression", "The axial compression exceeds the moment couple: both flanges "
                 "are in compression; the 'tension' flange force is negative.")  # fmt: skip
    return {
        "tension_flange_force": tension,
        "compression_flange_force": compression,
        "lever_arm": arm,
        "couple_force": m * 1e3 / arm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moment connection flange forces from moment and axial force",
        version="1.0.0",
        summary=(
            "Splits the end moment of a beam into a couple of flange forces and adds half the axial force to "
            "each flange: the design forces for flange welds, flange plates, bolts and column stiffeners in a "
            "moment connection."
        ),
        keywords=(
            "flange force",
            "moment connection flange force",
            "flange plate force",
            "M/(d - tf)",
            "翼缘力",
            "刚接节点 翼缘拉力",
            "翼缘板 受力",
        ),
        inputs=(
            Param("moment", "Beam end moment at the connection.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "axial_force",
                "Beam axial force, tension positive.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="Bending only.",
            ),
            Param("beam_depth", "Overall beam depth.", unit="mm", symbol="d", **_POS),
            Param("flange_thickness", "Beam flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param(
                "flange_plate_thickness",
                "Thickness of flange plates on the outside of the flanges; leave empty for direct flange connections.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("tension_flange_force", "Force in the tension flange (or flange plate).", "kN", "P_f,t"),
            Output("compression_flange_force", "Force in the compression flange (or flange plate).", "kN", "P_f,c"),
            Output("lever_arm", "Distance between flange force centroids.", "mm", "d_m", intermediate=True),
            Output("couple_force", "M/d_m.", "kN", "M/d_m", intermediate=True),
        ),
        formulas=(
            "d_m = d − t_f   or   d + t_p (flange plates)",
            "P_f,t = M/d_m + N/2,   P_f,c = M/d_m − N/2",
        ),
        assumptions=("Flanges carry the moment and axial force; the web carries the shear.",),
        limitations=("Unequal flanges, haunches and moment carried by the web are not covered.",),
        sources=(STATICS,),
        related=("mechanical/G-6009", "mechanical/G-6006"),
        formula=_formula,
    )
)
