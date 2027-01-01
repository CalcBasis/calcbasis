"""mechanical/B-103 — ISO 3506-1 stainless steel bolts and screws: strength of the property classes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .b100_fine_pitch_threads import SIZES, basic

CALC_ID = "mechanical/B-103"

ISO_3506 = Source(
    title="ISO 3506-1:2020 Fasteners, mechanical properties of corrosion-resistant stainless steel fasteners, "
    "part 1: bolts, screws and studs",
    publisher="ISO",
    year=2020,
    license_status="method_cited",
    note="Minimum tensile strength and 0.2 % stress of each property class entered as data in our own layout. "
    "Compared with the Fastenal reference Mechanical Properties of Metric Fasteners (2016) for the austenitic "
    "classes 50, 70 and 80 and the martensitic and ferritic classes, and with the torqbolt.com table for the "
    "austenitic classes including class 100 and the elongation factors. The strengths of class 100 (added in 2020) also "
    "with the Total Materia entry for A4-100; its elongation factor has the torqbolt.com source only.",
)

# class: (steel groups, Rm min, Rp0.2 min [MPa], elongation after fracture as a multiple of d or None)
CLASSES: dict[str, tuple[str, float, float, float | None]] = {
    "A-50": ("austenitic A1 to A5", 500.0, 210.0, 0.6),
    "A-70": ("austenitic A1 to A5", 700.0, 450.0, 0.4),
    "A-80": ("austenitic A1 to A5", 800.0, 600.0, 0.3),
    "A-100": ("austenitic A4, A5, A8", 1000.0, 800.0, 0.2),
    "C1-50": ("martensitic C1", 500.0, 250.0, None),
    "C1-70": ("martensitic C1", 700.0, 410.0, None),
    "C3-80": ("martensitic C3", 800.0, 640.0, None),
    "C4-50": ("martensitic C4", 500.0, 250.0, None),
    "C4-70": ("martensitic C4", 700.0, 410.0, None),
    "F1-45": ("ferritic F1", 450.0, 250.0, None),
    "F1-60": ("ferritic F1", 600.0, 410.0, None),
}


def _formula(v, ctx):
    pc = v["property_class"]
    _, rm, rp, elong = CLASSES[pc]
    out = {"tensile_strength": rm, "stress_0p2": rp, "yield_ratio": rp / rm}
    if elong is not None:
        out["elongation_factor"] = elong
    if pc == "A-100":
        ctx.warn(
            "one_public_source",
            "The elongation factor of class A-100 was compared with one public source only; its strengths with two.",
        )
    d = v["nominal_diameter"]
    if d is not None:
        row = next((r for size, r in SIZES.items() if abs(size - d) <= 1.0e-6), None)
        if row is None:
            ctx.warn("size_not_selected", f"M{d:g} is not an ISO 262 selected size; loads are not given.")
        else:
            *_, a_s = basic(d, row[0])
            out["stress_area"] = a_s
            out["tensile_load"] = a_s * rm / 1000.0
            out["load_at_0p2"] = a_s * rp / 1000.0
        if pc.startswith("F1") and d > 24.0:
            ctx.warn("ferritic_size_limit", "Ferritic classes F1-45 and F1-60 apply up to M24 only.")
        if pc in ("A-80", "A-100") and d > 24.0:
            ctx.warn(
                "high_class_large_size",
                "High austenitic classes are hard to obtain in large sizes; confirm availability with the supplier.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ISO 3506-1 stainless steel bolt property classes",
        version="1.0.1",
        summary=(
            "Gives the minimum tensile strength and 0.2 % stress of an ISO 3506-1 stainless steel bolt property "
            "class (austenitic A-50 to A-100, martensitic C1, C3, C4, ferritic F1), the elongation factor for the "
            "austenitic classes, and with a nominal size the coarse thread stress area and the corresponding "
            "minimum tensile and 0.2 % loads."
        ),
        keywords=(
            "ISO 3506",
            "A2-70",
            "A4-80",
            "stainless steel bolt",
            "property class",
            "0.2% proof stress",
            "不锈钢螺栓",
            "性能等级",
            "规定塑性延伸强度",
        ),
        inputs=(
            Param(
                "property_class",
                "Property class; the steel group letter and number (A2, A4 ...) does not change the strength. "
                "A2-70 is A-70, A4-80 is A-80.",
                kind="choice",
                choices=tuple(CLASSES),
            ),
            Param(
                "nominal_diameter",
                "Nominal thread diameter, coarse pitch, for the loads. Optional.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
        ),
        outputs=(
            Output("tensile_strength", "Minimum tensile strength Rm.", "MPa", "R_m"),
            Output("stress_0p2", "Minimum stress at 0.2 % non-proportional elongation Rp0.2.", "MPa", "R_{p0.2}"),
            Output("yield_ratio", "Rp0.2 over Rm.", "1", "R_{p0.2}/R_m", intermediate=True),
            Output("elongation_factor", "Minimum elongation after fracture as a multiple of d.", "1", "A/d"),
            Output("stress_area", "Tensile stress area of the coarse thread.", "mm**2", "A_s"),
            Output("tensile_load", "Minimum tensile load A_s Rm.", "kN", "F_m"),
            Output("load_at_0p2", "Minimum load at 0.2 % stress A_s Rp0.2.", "kN", "F_{p0.2}"),
        ),
        formulas=("F_m = A_s R_m", "F_p0.2 = A_s R_p0.2"),
        assumptions=("Bolts, screws and studs of the full loadability type, coarse thread.",),
        limitations=(
            "Room temperature properties; stainless steels lose strength at higher temperatures and austenitic "
            "classes gall easily, so tightening torques need a suitable lubricant.",
            "Nuts (ISO 3506-2) and set screws are not covered.",
        ),
        sources=(ISO_3506,),
        related=("mechanical/B-56", "mechanical/B-10", "mechanical/B-100", "mechanical/B-02-short"),
        formula=_formula,
    )
)
