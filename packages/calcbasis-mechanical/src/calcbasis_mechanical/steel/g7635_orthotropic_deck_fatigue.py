"""mechanical/G-7635 — fatigue of the details of an orthotropic steel deck, FHWA orthotropic deck manual, 5.3 and 5.7."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7635"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361
# category: detail constant (ksi³), threshold (ksi)
_CATEGORY = {"A": (250.0e8, 24.0), "B": (120.0e8, 16.0), "C": (44.0e8, 10.0), "D": (22.0e8, 7.0)}
# detail: category, Fatigue I load factor, stress cycles for each truck
_DETAIL = {
    "rib_to_deck_weld": ("C", 2.25, 5.0),
    "rib_splice_welded": ("D", 1.5, 1.0),
    "rib_splice_bolted": ("B", 1.5, 1.0),
    "deck_splice_in_plane": ("D", 2.25, 5.0),
    "deck_splice_out_of_plane": ("C", 2.25, 5.0),
    "rib_at_floorbeam": ("C", 1.5, 1.0),
    "floorbeam_at_rib": ("C", 1.5, 1.0),
    "rib_wall_at_cutout": ("C", 2.25, 1.0),
    "floorbeam_at_cutout": ("C", 2.25, 1.0),
    "cutout_edge": ("A", 2.25, 1.0),
}


def _stress(near, far):
    return near if far is None else 1.5 * near - 0.5 * far


def _formula(v, ctx):
    category, factor, cycles = _DETAIL[v["detail"]]
    constant, threshold = _CATEGORY[category]
    constant, threshold = constant * _KSI**3, threshold * _KSI
    high = _stress(v["stress_max"], v["stress_max_far"])
    low = _stress(v["stress_min"], v["stress_min_far"])
    swing = abs(high - low)
    if swing == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stress range is zero. No result is returned.",
            hint="Enter the largest and the smallest stress while the truck passes.",
        )
    impact = 1.0 + v["dynamic_allowance"]
    out = {
        "infinite_life_ratio": factor * impact * swing / threshold,
        "range_infinite": factor * impact * swing,
        "threshold": threshold,
        "stress_range": swing,
        "load_factor": factor,
    }
    if v["trucks_per_day"] is not None:
        number = 365.0 * v["design_life"] * cycles * v["trucks_per_day"]
        resistance = (constant / number) ** (1.0 / 3.0)
        out |= {
            "cycles": number,
            "range_finite": 0.75 * impact * swing,
            "finite_resistance": resistance,
            "finite_life_ratio": 0.75 * impact * swing / resistance,
        }
    if out["infinite_life_ratio"] > 1.0:
        if "finite_life_ratio" not in out:
            ctx.warn(
                "no_infinite_life", "The detail has no infinite life. Enter trucks_per_day to check a finite life."
            )
        elif out["finite_life_ratio"] > 1.0:
            ctx.warn("overstressed", "The stress range is too high for infinite life and for the design life.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of an orthotropic steel deck detail from local structural stress (FHWA manual)",
        version="1.0.0",
        summary="Fatigue check of a weld, splice or cut-out of an orthotropic steel bridge deck: stress range by extrapolation to the weld toe, for infinite life and for a design life with the daily truck traffic.",
        keywords=(
            "orthotropic steel deck fatigue",
            "rib-to-deck weld fatigue",
            "local structural stress extrapolation weld toe",
            "hot spot stress orthotropic deck",
            "rib to floorbeam cut-out fatigue",
            "正交异性钢桥面板 疲劳",
            "U 肋 焊缝 热点应力 疲劳",
            "钢桥面板 横隔板 弧形切口 疲劳",
        ),
        inputs=(
            Param(
                "detail",
                "Detail of the deck. The two at_cutout welds are for floorbeams with a cut-out below the rib.",
                kind="choice",
                choices=(
                    "rib_to_deck_weld",
                    "rib_splice_welded",
                    "rib_splice_bolted",
                    "deck_splice_in_plane",
                    "deck_splice_out_of_plane",
                    "rib_at_floorbeam",
                    "floorbeam_at_rib",
                    "rib_wall_at_cutout",
                    "floorbeam_at_cutout",
                    "cutout_edge",
                ),
            ),
            Param(
                "stress_max",
                "Largest live load stress at 0.5·t from the weld toe, or the nominal stress. Tension is positive.",
                unit="MPa",
                symbol="σ_1,max",
            ),
            Param(
                "stress_max_far",
                "The same at 1.5·t. Leave it out for a nominal stress.",
                unit="MPa",
                symbol="σ_2,max",
                required=False,
            ),
            Param(
                "stress_min",
                "Smallest live load stress at 0.5·t, or the nominal stress. Compression is negative.",
                unit="MPa",
                symbol="σ_1,min",
                default=0.0,
                default_reason="No stress reversal.",
            ),
            Param("stress_min_far", "The same at 1.5·t.", unit="MPa", symbol="σ_2,min", required=False),
            Param(
                "dynamic_allowance",
                "Dynamic load allowance for fatigue.",
                unit="1",
                symbol="IM",
                default=0.15,
                default_reason="AASHTO LRFD value for fatigue.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("trucks_per_day", "Trucks per day in one lane.", unit="1", symbol="ADTT_SL", required=False, **_POS),
            Param(
                "design_life",
                "Design life in years.",
                unit="1",
                symbol="Y",
                default=75.0,
                default_reason="AASHTO LRFD design life.",
                **_POS,
            ),
        ),
        outputs=(
            Output("infinite_life_ratio", "Fatigue I range over the threshold.", "1", "η_I"),
            Output("finite_life_ratio", "Fatigue II range over the resistance.", "1", "η_II"),
            Output("range_infinite", "Factored stress range, Fatigue I.", "MPa", "Δσ_I"),
            Output("threshold", "Constant amplitude fatigue threshold.", "MPa", "ΔF_TH"),
            Output("range_finite", "Factored stress range, Fatigue II.", "MPa", "Δσ_II"),
            Output("finite_resistance", "Fatigue resistance for the design life.", "MPa", "ΔF_n"),
            Output("stress_range", "Stress range without factors.", "MPa", "Δσ", intermediate=True),
            Output("load_factor", "Load factor of Fatigue I.", "1", "γ_I", intermediate=True),
            Output("cycles", "Stress cycles in the design life.", "1", "N", intermediate=True),
        ),
        formulas=(
            "σ = 1.5·σ_1 − 0.5·σ_2, Δσ = |σ_max − σ_min|",
            "Δσ_I = γ_I·(1 + IM)·Δσ ≤ ΔF_TH",
            "γ_I = 2.25 at the deck plate and at the cut-out, else 1.5",
            "Δσ_II = 0.75·(1 + IM)·Δσ ≤ ΔF_n",
            "ΔF_n = (A_c/N)^(1/3)",
            "N = 365·Y·n·ADTT_SL, n = 5 at the deck plate, else 1",
        ),
        assumptions=(
            "The stresses come from a shell model with the refined truck of the manual, without load factors.",
            "Rib-to-deck welds have at least 70 % penetration and a root gap of at most 0.5 mm.",
            "The cut-out edge is ground smooth (category A).",
        ),
        limitations=(
            "One of the two checks must be met: infinite life, or the design life with the traffic given.",
            "Cracks from the weld root are not covered.",
            "Nominal stresses may be used only where they are defined: rib splices, deck splices and the rib-to-deck weld.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "orthotropic",
                "5.2.3, 5.3, 5.5.1.3, 5.7 and table 5-1, examples 11.1.6 and 11.2.5",
                "The examples print factored ranges of 55.9, 40.0, 39.5 and 28.3 MPa, and 47.7 and 65.3 MPa for a finite life. The 34.3 MPa printed for the rib splice does not follow from its stresses, which give 30.5 MPa.",
            ),
            fhwa(
                "superstructures",
                "tables 6.5.5.2.2.1.1-1 and -2 (pages 6.405 to 6.406)",
                "Thresholds and constants of the detail categories.",
            ),
        ),
        related=(
            "mechanical/G-7634",
            "mechanical/G-7195",
        ),
        formula=_formula,
    )
)
