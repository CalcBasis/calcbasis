"""mechanical/V-1010 — corrosion allowance from corrosion rate and design life."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1010"

DEFINITION = Source(
    title="Definition of the corrosion allowance (rate times life); GB/T 150.1-2024, 5.3.6.3; ASME Section VIII "
    "Division 1, UG-25",
    license_status="method_cited",
    note="Both codes leave the allowance to the designer: it is to cover the metal lost over the design life "
    "on every surface in contact with the fluid or the weather. GB/T 150.1 (4.3.6 in the public 2011 copy, 5.3.6 in the 2024 edition) sets the "
    "thickness addition as C = C1 + C2 with C2 the corrosion allowance fixed from the expected life and the "
    "corrosion rate; its floor of 1 mm for carbon and low-alloy steel in compressed air, steam or water was "
    "first restated from memory and was checked on 2026-12-17 against clause 5.3.6.3 c) of the 2024 edition. UG-25 was not read.",
)


def _formula(v, ctx):
    life = v["design_life"]
    inside = v["corrosion_rate"] * life
    outside = (v["external_corrosion_rate"] or 0.0) * life
    total = inside + outside
    out = {"corrosion_allowance": total, "internal_allowance": inside, "external_allowance": outside}
    floor = v["minimum_allowance"]
    if floor is not None and total < floor:
        out["corrosion_allowance"] = floor
        ctx.warn(
            "minimum_allowance_governs",
            f"Rate times life gives {total:.3g} mm; the minimum allowance of {floor:g} mm is used.",
        )
    if out["corrosion_allowance"] > 6.0:
        ctx.warn(
            "large_allowance",
            f"An allowance of {out['corrosion_allowance']:.3g} mm is large: a more resistant material, a lining "
            "or cladding, or a shorter replacement interval is usually compared with it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion allowance from corrosion rate and design life",
        version="1.0.1",
        summary=(
            "Metal to add to the required thickness so that a vessel still has it at the end of its design "
            "life: corrosion rate times life on the inside and, where it applies, the outside, with an optional "
            "minimum."
        ),
        keywords=(
            "corrosion allowance",
            "design life",
            "corrosion rate",
            "thickness addition",
            "腐蚀裕量",
            "设计寿命",
            "腐蚀速率",
            "厚度附加量",
        ),
        inputs=(
            Param(
                "corrosion_rate",
                "Expected uniform corrosion rate on the fluid side. From plant experience or corrosion data "
                "for the material and fluid; no default.",
                unit="mm/year",
                symbol="CR",
                hard_min=0.0,
                soft_max=1.0,
                range_reason="Above about 1 mm/year an allowance is rarely the economic answer.",
            ),
            Param(
                "design_life",
                "Design life of the vessel.",
                unit="year",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "external_corrosion_rate",
                "Corrosion rate on the other surface (optional; jacket side, weather, under insulation).",
                unit="mm/year",
                symbol="CR_e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "minimum_allowance",
                "Smallest allowance accepted by the code or the specification (optional).",
                unit="mm",
                symbol="c_min",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("corrosion_allowance", "Corrosion allowance to add to the required thickness.", "mm", "c"),
            Output("internal_allowance", "Part for the fluid side.", "mm", "c_i", intermediate=True),
            Output("external_allowance", "Part for the other surface.", "mm", "c_e", intermediate=True),
        ),
        formulas=("c = max(CR·τ + CR_e·τ, c_min)",),
        assumptions=("Uniform loss of metal at a constant rate over the whole life.",),
        limitations=(
            "Does not cover pitting, crevice or stress corrosion, erosion or hydrogen damage: an allowance does "
            "not protect against these.",
            "The corrosion rate is not given here.",
        ),
        sources=(DEFINITION,),
        related=("mechanical/V-1003", "mechanical/V-1314"),
        formula=_formula,
    )
)
