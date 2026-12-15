"""mechanical/P-719 — buoyancy check of a buried pipe below the water table."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-719"
G = 9.80665

ARCHIMEDES = Source(
    title="Archimedes' principle applied to a buried pipe: uplift against pipe weight and the submerged soil "
    "prism above the pipe",
    license_status="own_derivation",
    note="Uplift per unit length is ρ_w·g·π·D²/4. Resistance is the weight of the pipe (and contents, if "
    "counted) plus the submerged weight of the soil prism of width D above the crown, γ′·D·H. Soil friction "
    "on the sides of the prism and the soil between crown and springline are neglected, which is conservative. "
    "The same balance appears in buried-pipe design manuals such as AWWA M11 and M45, which were not consulted.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    cover = v["cover_depth"]
    gamma = v["submerged_soil_unit_weight"] * 1e3
    uplift = v["water_density"] * G * math.pi / 4.0 * d**2
    weight = v["pipe_weight_per_length"] + v["contents_weight_per_length"]
    soil = gamma * d * cover
    factor = (weight + soil) / uplift
    out = {
        "safety_factor": factor,
        "buoyant_force": uplift,
        "resisting_force": weight + soil,
        "net_downward_force": weight + soil - uplift,
        "soil_weight": soil,
    }
    required = v["required_safety_factor"]
    if required is not None:
        need = required * uplift - weight
        out["minimum_cover"] = max(need, 0.0) / (gamma * d)
        out["added_weight_needed"] = max(need - soil, 0.0)
    if factor < 1.0:
        ctx.warn(
            "pipe_floats",
            f"The uplift ({uplift:.0f} N/m) exceeds the pipe weight plus soil cover ({weight + soil:.0f} N/m): the "
            "pipe floats when the ground is flooded. Add cover, concrete coating, saddle weights or anchors.",
        )
    elif required is not None and factor < required:
        ctx.warn(
            "below_required_safety_factor",
            f"The safety factor against flotation is {factor:.2f}, below the required {required:g}.",
        )
    return out


def _force(name: str, description: str, symbol: str, **kw) -> Param:
    return Param(name, description, unit="N/m", symbol=symbol, hard_min=0.0, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Buried pipe buoyancy check",
        version="1.0.0",
        summary=(
            "Safety factor against flotation of a buried pipe with the water table at the ground surface: "
            "uplift ρ_w·g·π·D²/4 against the weight of the pipe plus the submerged soil prism above it, "
            "γ′·D·H. Gives the minimum cover and the extra weight needed for a required safety factor."
        ),
        keywords=(
            "buried pipe buoyancy",
            "pipe flotation check",
            "anti-flotation cover depth",
            "buoyancy control pipeline",
            "concrete weight coating",
            "埋地管抗浮",
            "管道浮力校核",
            "最小覆土深度",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the pipe including any coating or insulation that displaces water.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force(
                "pipe_weight_per_length",
                "Weight in air of the pipe with its lining and coating, per unit length (mechanical/P-105).",
                "w_p",
                hard_min_exclusive=True,
            ),
            _force(
                "contents_weight_per_length",
                "Weight of the contents per unit length that can be relied on to be present.",
                "w_c",
                default=0.0,
                default_reason="an empty pipe is the governing case: lines are empty during construction, "
                "maintenance and gas service",
            ),
            Param(
                "cover_depth",
                "Depth of soil from the ground surface to the top of the pipe.",
                unit="m",
                symbol="H",
                hard_min=0.0,
            ),
            Param(
                "submerged_soil_unit_weight",
                "Submerged (buoyant) unit weight of the backfill: saturated unit weight minus the unit weight of "
                "water. Often 8 to 11 kN/m³ for mineral soils; take it from the geotechnical report. No default.",
                unit="kN/m**3",
                symbol="γ′",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=4.0,
                soft_max=13.0,
                range_reason="submerged unit weights of mineral soils lie between about 7 and 12 kN/m³; lower "
                "values mean peat or liquefiable fill, which gives little reliable restraint.",
            ),
            Param(
                "water_density",
                "Density of the groundwater.",
                unit="kg/m**3",
                symbol="ρ_w",
                default=1000.0,
                default_reason="fresh groundwater; use about 1025 kg/m³ for seawater and more for drilling mud "
                "or liquefied soil",
                hard_min=900.0,
                hard_max=2200.0,
            ),
            Param(
                "required_safety_factor",
                "Safety factor against flotation required by the project. Optional: when given, the minimum cover "
                "and the extra weight needed are returned. Values between 1.1 and 1.5 are common; the owner's "
                "specification governs.",
                symbol="SF_req",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("safety_factor", "Resisting force over buoyant force.", "1", "SF"),
            Output("buoyant_force", "Uplift per unit length.", "N/m", "F_b"),
            Output("resisting_force", "Pipe, contents and soil prism per unit length.", "N/m", "F_r"),
            Output("net_downward_force", "Resisting minus buoyant force (negative: the pipe floats).", "N/m", "F_net"),
            Output("minimum_cover", "Cover at which the required safety factor is just met.", "m", "H_min"),
            Output(
                "added_weight_needed",
                "Extra submerged weight per unit length needed at the given cover (0 if none).",
                "N/m",
                "w_add",
            ),
            Output(
                "soil_weight", "Submerged weight of the soil prism per unit length.", "N/m", "w_s", intermediate=True
            ),
        ),
        formulas=(
            "F_b = ρ_w·g·π·D²/4",
            "F_r = w_p + w_c + γ′·D·H",
            "SF = F_r/F_b",
            "H_min = (SF_req·F_b − w_p − w_c)/(γ′·D)",
        ),
        assumptions=(
            "The water table is at the ground surface, so all the cover is submerged: the worst case.",
            "Only the soil prism of width D directly above the crown resists uplift; shear on its sides and the "
            "soil between crown and springline are ignored.",
            "The pipe is long and straight, so the check is per unit length.",
        ),
        limitations=(
            "Added weight must be the submerged weight of the weights or coating: concrete loses about 40 % of "
            "its weight under water. Coating also increases the diameter, so rerun with the coated diameter.",
            "Not for liquefiable soils, river and sea crossings with scour, or pipes in open water.",
            "Does not design anchors, saddle weights or their spacing, and does not check the pipe for the "
            "bending between weights.",
        ),
        sources=(ARCHIMEDES,),
        related=("mechanical/P-105", "mechanical/P-702"),
        formula=_formula,
    )
)
