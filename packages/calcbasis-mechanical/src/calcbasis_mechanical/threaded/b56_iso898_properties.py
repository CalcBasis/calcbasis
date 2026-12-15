"""mechanical/B-56 — minimum strength and proof stress of a bolt by ISO 898-1 property class."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-56"

ISO_898_1_DATA = Source(
    title="ISO 898-1, Mechanical properties of fasteners made of carbon steel and alloy steel — Part 1: Bolts, "
    "screws and studs with specified property classes — Coarse thread and fine pitch thread",
    publisher="ISO",
    license_status="method_cited",
    note="Individual strength values per property class, entered as data. No text or complete table is "
    "reproduced. Classes 4.6 to 8.8, 10.9 and 12.9 were compared with a fastener supplier's published summary "
    "of the standard; class 9.8 was entered from memory. Not checked against the current edition itself.",
)

# class: (R_m nominal, R_m min, yield nominal, yield min, proof stress S_p, kind of yield value)   [MPa]
# Class 8.8 has two rows: up to 16 mm, and above 16 mm.
TABLE: dict[str, tuple[float, float, float, float, float, str]] = {
    "4.6": (400.0, 400.0, 240.0, 240.0, 225.0, "lower yield strength R_eL"),
    "4.8": (400.0, 420.0, 320.0, 340.0, 310.0, "stress at 0.0048 d non-proportional elongation R_pf"),
    "5.6": (500.0, 500.0, 300.0, 300.0, 280.0, "lower yield strength R_eL"),
    "5.8": (500.0, 520.0, 400.0, 420.0, 380.0, "stress at 0.0048 d non-proportional elongation R_pf"),
    "6.8": (600.0, 600.0, 480.0, 480.0, 440.0, "stress at 0.0048 d non-proportional elongation R_pf"),
    "8.8": (800.0, 800.0, 640.0, 640.0, 580.0, "0.2 % proof strength R_p0.2"),
    "8.8>16": (800.0, 830.0, 640.0, 660.0, 600.0, "0.2 % proof strength R_p0.2"),
    "9.8": (900.0, 900.0, 720.0, 720.0, 650.0, "0.2 % proof strength R_p0.2"),
    "10.9": (1000.0, 1040.0, 900.0, 940.0, 830.0, "0.2 % proof strength R_p0.2"),
    "12.9": (1200.0, 1220.0, 1080.0, 1100.0, 970.0, "0.2 % proof strength R_p0.2"),
}
CLASSES = ("4.6", "4.8", "5.6", "5.8", "6.8", "8.8", "9.8", "10.9", "12.9")
SIZE_LIMIT = 16.0  # mm: class 8.8 changes row above this diameter, class 9.8 ends here


def row(property_class: str, diameter: float | None) -> tuple[float, float, float, float, float, str]:
    """Table row for a class and a nominal diameter in mm (the diameter only matters for class 8.8)."""
    if property_class == "8.8" and diameter is not None and diameter > SIZE_LIMIT:
        return TABLE["8.8>16"]
    return TABLE[property_class]


def _formula(v, ctx):
    cls, d, area = v["property_class"], v["nominal_diameter"], v["stress_area"]
    if cls == "8.8" and d is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: class 8.8 has different minimum values up to 16 mm and above 16 mm, so "
            "nominal_diameter is needed.",
            hint="Give nominal_diameter, for example 12 mm.",
        )
    if cls == "9.8" and d is not None and d > SIZE_LIMIT:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: property class 9.8 is specified only up to 16 mm "
            f"nominal diameter, and {d:g} mm was given. No result is returned.",
            hint="Use class 8.8 or 10.9 for larger diameters.",
        )
    tensile_nom, tensile_min, yield_nom, yield_min, proof, kind = row(cls, d)
    out = {
        "min_tensile_strength": tensile_min,
        "min_yield_strength": yield_min,
        "proof_stress": proof,
        "nominal_tensile_strength": tensile_nom,
        "nominal_yield_strength": yield_nom,
        "proof_to_yield_ratio": proof / yield_min,
    }
    if area is not None:
        out["min_tensile_load"] = tensile_min * area
        out["proof_load"] = proof * area
        out["min_yield_load"] = yield_min * area
    ctx.warn(
        "yield_definition",
        f"For class {cls} the yield value is the {kind}.",
    )
    if cls == "12.9":
        ctx.warn(
            "class_12_9_caution",
            "Class 12.9 fasteners are sensitive to hydrogen embrittlement and stress corrosion; the standard "
            "advises caution in their use, in particular with coatings and in corrosive environments.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum strength and proof stress by property class (ISO 898-1 data)",
        version="1.0.0",
        summary=(
            "Minimum mechanical properties of a carbon or alloy steel bolt, screw or stud of a given ISO 898-1 "
            "property class (4.6 to 12.9): minimum tensile strength, minimum yield or 0.2 % proof strength, and "
            "the stress under proof load, with the difference between class 8.8 up to 16 mm and above. With a "
            "stress area it also returns the minimum ultimate tensile load and the proof load. These are the "
            "tabulated minimum values of the standard; mechanical/B-10 gives only the nominal values encoded in "
            "the designation."
        ),
        keywords=(
            "ISO 898-1",
            "property class",
            "minimum tensile strength",
            "proof stress",
            "proof load",
            "0.2 % proof strength",
            "8.8",
            "10.9",
            "12.9",
            "性能等级",
            "保证应力",
            "保证载荷",
            "最小抗拉强度",
            "屈服强度",
        ),
        inputs=(
            Param(
                "property_class",
                'Property class as marked on the fastener, as text, for example "8.8".',
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "nominal_diameter",
                "Nominal thread diameter. Required for class 8.8, whose minimum values change above 16 mm; used "
                "to refuse class 9.8 above 16 mm; otherwise optional.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1.6,
                soft_max=39.0,
                range_reason="the standard covers coarse threads M1.6 to M39; outside that range the values "
                "need agreement with the manufacturer.",
            ),
            Param(
                "stress_area",
                "Tensile stress area A_s of the thread (from mechanical/B-01). Optional: if given, the loads "
                "are returned.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("min_tensile_strength", "Minimum tensile strength.", "MPa", "R_m,min"),
            Output(
                "min_yield_strength",
                "Minimum lower yield strength, 0.2 % proof strength or R_pf, whichever the standard specifies "
                "for the class (named in the warning yield_definition).",
                "MPa",
                "R_e,min",
            ),
            Output("proof_stress", "Stress under proof load.", "MPa", "S_p"),
            Output("min_tensile_load", "R_m,min · A_s (only when stress_area is given).", "N", "F_m,min"),
            Output("proof_load", "S_p · A_s (only when stress_area is given).", "N", "F_p"),
            Output("nominal_tensile_strength", "Nominal tensile strength of the class.", "MPa", intermediate=True),
            Output("nominal_yield_strength", "Nominal yield strength of the class.", "MPa", intermediate=True),
            Output("proof_to_yield_ratio", "S_p / R_e,min.", "1", intermediate=True),
            Output("min_yield_load", "R_e,min · A_s (only when stress_area is given).", "N", intermediate=True),
        ),
        formulas=(
            "table look-up by property class (and by diameter for class 8.8)",
            "F_m,min = R_m,min · A_s",
            "F_p = S_p · A_s",
        ),
        assumptions=(
            "The fastener is made, tested and marked to ISO 898-1, with coarse or fine pitch ISO metric thread.",
            "Values at ambient temperature (10 °C to 35 °C).",
        ),
        limitations=(
            "Strength values only: no hardness, elongation, impact or torsional requirements.",
            "No reduction for elevated or low temperature.",
            "Not for stainless steel fasteners (ISO 3506), non-ferrous fasteners, nuts (ISO 898-2) or set screws.",
            "The loads use the stress area you give. The standard tabulates loads for standard threads with "
            "its own rounding, which can differ in the last digits.",
            "Class 9.8 was entered from memory; the other classes were compared with a supplier's summary of "
            "the standard. None were checked against the current edition itself.",
        ),
        sources=(ISO_898_1_DATA,),
        related=("mechanical/B-01", "mechanical/B-10", "mechanical/B-05", "mechanical/B-16"),
        formula=_formula,
    )
)
