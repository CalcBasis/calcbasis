"""mechanical/D-6103 — vessel and carbon dioxide of a supercritical extraction plant."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, positive, share

CALC_ID = "mechanical/D-6103"


def _formula(v, ctx):
    vessels, extraction, handling = v["vessel_count"], v["extraction_time"], v["handling_time"]
    batches = vessels * v["hours_per_day"] / (extraction + handling)
    charge = v["raw_material_per_day"] / batches
    volume = charge / v["bulk_density"] / v["fill_share"]
    diameter = (4.0 * volume / (math.pi * v["height_ratio"])) ** (1.0 / 3.0)
    area = math.pi / 4.0 * diameter**2
    flow = charge * v["solvent_ratio"] / extraction  # kg/h for one vessel
    speed = flow / 3600.0 / v["fluid_density"] / area
    return {
        "vessel_volume": volume * 1000.0,
        "vessel_diameter": diameter * 1000.0,
        "vessel_height": diameter * v["height_ratio"] * 1000.0,
        "charge": charge,
        "batches_per_day": batches,
        "fluid_flow": flow,
        "mean_plant_flow": flow * vessels * extraction / (extraction + handling),
        "superficial_velocity": speed * 1000.0,
        "residence_time": v["void_share"] * volume * v["fill_share"] * v["fluid_density"] / flow * 60.0,
        "extract_per_day": v["raw_material_per_day"] * v["extract_yield"],
        "extract_in_fluid": 1000.0 * v["extract_yield"] / v["solvent_ratio"],
        "fluid_loss_per_batch": volume * v["loss_density"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Supercritical extraction: vessel size and CO2 flow",
        version="1.0.0",
        summary=(
            "Volume and size of the extraction vessels, batches per day, circulating carbon dioxide, its velocity "
            "and residence time, and the carbon dioxide lost at each opening, from the raw material per day and "
            "the results of a test."
        ),
        keywords=(
            "supercritical extraction",
            "CO2 extraction",
            "extractor volume",
            "solvent to feed ratio",
            "batch extraction plant",
            "超临界萃取",
            "二氧化碳萃取",
            "萃取釜容积",
            "溶剂比",
            "萃取批次",
        ),
        inputs=(
            positive("raw_material_per_day", "Raw material per day.", "kg/day", "M_d"),
            positive("bulk_density", "Bulk density of the raw material in the vessel.", "kg/m**3", "ρ_b"),
            positive("solvent_ratio", "Carbon dioxide per kg of raw material, from the test.", "1", "R_s"),
            positive("extraction_time", "Time with flow through the vessel, per batch.", "hour", "t_x"),
            positive(
                "handling_time", "Time per batch to empty, fill, close, build up and release pressure.", "hour", "t_h"
            ),
            positive("fluid_density", "Density of the carbon dioxide at the state in the vessel.", "kg/m**3", "ρ_f"),
            share("extract_yield", "Extract per kg of raw material.", "y_x"),
            positive(
                "vessel_count",
                "Number of vessels.",
                "1",
                "n_v",
                required=False,
                default=2,
                default_reason="one vessel is filled while the other extracts",
                whole=True,
                hard_max=100,
            ),
            positive(
                "hours_per_day",
                "Operating hours per day.",
                "hour/day",
                "H_d",
                required=False,
                default=24.0,
                default_reason="day and night",
                hard_max=24.0,
            ),
            share(
                "fill_share",
                "Share of the vessel volume filled with raw material.",
                "y_f",
                required=False,
                default=1.0,
                default_reason="basket fills the vessel",
                hard_min_exclusive=True,
            ),
            positive(
                "height_ratio",
                "Inner height over diameter.",
                "1",
                "R_h",
                required=False,
                default=5.0,
                default_reason="slim vessel, light closure",
            ),
            share(
                "void_share",
                "Share of voids in the bed.",
                "ε",
                required=False,
                default=0.4,
                default_reason="loose particles",
                hard_min_exclusive=True,
            ),
            Param(
                "loss_density",
                "Density of the carbon dioxide left in the vessel when it is vented.",
                unit="kg/m**3",
                symbol="ρ_v",
                required=False,
                default=0.0,
                default_reason="loss not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("vessel_volume", "Inner volume of one vessel.", "L", "V"),
            Output("vessel_diameter", "Inner diameter.", "mm", "d_i"),
            Output("vessel_height", "Inner height.", "mm", "H"),
            Output("charge", "Raw material per batch and vessel.", "kg", "m_c"),
            Output("batches_per_day", "Batches per day in all vessels.", "1/day", "n_d"),
            Output("fluid_flow", "Carbon dioxide through a vessel while it extracts.", "kg/h", "G_c"),
            Output("mean_plant_flow", "Mean flow of all vessels.", "kg/h", "G_m"),
            Output("superficial_velocity", "Velocity in the empty vessel.", "mm/s", "u"),
            Output("residence_time", "Residence time of the carbon dioxide in the bed.", "min", "t_r"),
            Output("extract_per_day", "Extract per day.", "kg/day", "M_x"),
            Output("extract_in_fluid", "Mean extract in the carbon dioxide.", "g/kg", "c_x"),
            Output("fluid_loss_per_batch", "Carbon dioxide vented per batch.", "kg", "m_l"),
        ),
        formulas=(
            "n_d = n_v·H_d/(t_x + t_h), m_c = M_d/n_d",
            "V = 1000·m_c/(ρ_b·y_f)",
            "d_i = 1000·[4·V/(1000·π·R_h)]^(1/3), H = R_h·d_i",
            "G_c = m_c·R_s/t_x, G_m = n_v·G_c·t_x/(t_x + t_h)",
            "u = 1000·G_c/[3600·ρ_f·π/4·(d_i/1000)²]",
            "t_r = 60·ε·y_f·(V/1000)·ρ_f/G_c",
            "M_x = M_d·y_x, c_x = 1000·y_x/R_s",
            "m_l = ρ_v·V/1000",
        ),
        assumptions=(
            (
                "Test and plant use the same pressure, temperature, particle size and carbon dioxide per kg of "
                "raw material."
            ),
            ("The yield of the plant is that of the test."),
        ),
        limitations=(
            (
                "Scaling with the same carbon dioxide per kg of raw material holds when the solubility limits. "
                "When diffusion inside the particles limits, keep the extraction time of the test."
            ),
            ("The vessel is a pressure vessel with quick closure: its wall and closure need their own design."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-6001",
            "mechanical/D-6006",
            "mechanical/D-6008",
        ),
        formula=_formula,
    )
)
