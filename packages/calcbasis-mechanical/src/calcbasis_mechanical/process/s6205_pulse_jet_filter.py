"""mechanical/S-6205 — gas-to-cloth ratio of a pulse-jet bag filter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BAGHOUSE, MECHANICS, positive

CALC_ID = "mechanical/S-6205"

FOOT = 0.3048
GRAINS = 7000.0 / 453.59237 * FOOT**3  # grains per cubic foot in one g/m³
SERVICE = {"nuisance_venting": 1.0, "product_collection": 0.9, "process_gas": 0.8}


def _formula(v, ctx):
    hot = v["gas_temperature"] * 1.8 + 32.0
    load = v["dust_load"] * GRAINS
    used_hot, used_load = min(max(hot, 50.0), 275.0), min(max(load, 0.05), 100.0)
    if used_hot != hot:
        ctx.warn("temperature_limit", "The equation holds from 50 to 275 °F (10 to 135 °C); the limit was used.")
    if used_load != load:
        ctx.warn("load_limit", "The equation holds from 0.05 to 100 gr/ft³ (0.11 to 229 g/m³); the limit was used.")
    fine = v["particle_diameter"]
    size = 0.8 if fine < 3.0 else 1.2 if fine > 100.0 else 0.7471 + 0.0853 * math.log(fine)
    feet = 2.878 * v["material_factor"] * SERVICE[v["service"]] * used_hot**-0.2335 * used_load**-0.06021 * size
    ratio = feet * FOOT if v["filter_velocity"] is None else v["filter_velocity"]
    area = v["gas_flow"] / 60.0 / ratio
    out = {
        "cloth_area": area,
        "ratio_used": ratio,
        "ratio_calculated": feet * FOOT,
        "dust_flow": v["gas_flow"] * v["dust_load"] / 1000.0,
    }
    if (v["bag_diameter"] is None) != (v["bag_length"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give both bag_diameter and bag_length, or neither.",
            hint="Together they give the number of bags.",
        )
    if v["bag_diameter"] is not None:
        bag = math.pi * v["bag_diameter"] * v["bag_length"] / 1e6
        count = math.ceil(area / bag * (1.0 - 1e-9))
        out |= {"bag_area": bag, "bags": count, "actual_velocity": v["gas_flow"] / 60.0 / (count * bag)}
    if ratio > feet * FOOT * (1.0 + 1e-9):
        ctx.warn("fast", "The chosen velocity is above the calculated one: more pressure loss and shorter bag life.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pulse-jet bag filter: air-to-cloth ratio and number of bags",
        version="1.0.0",
        summary=(
            "Filter velocity (air-to-cloth ratio) of a pulse-jet dust filter from the kind of dust, its size and "
            "load and the gas temperature by the factor method of the EPA cost manual, with the cloth area and "
            "the number of bags."
        ),
        keywords=(
            "air-to-cloth ratio",
            "gas-to-cloth ratio",
            "baghouse sizing",
            "pulse-jet filter area",
            "dust collector bags",
            "filter velocity bag filter",
            "布袋除尘器",
            "气布比",
            "过滤风速",
            "脉冲袋式除尘器",
            "滤袋数量",
            "除尘器过滤面积",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the temperature and pressure in the filter.", "m**3/h", "Q_g"),
            Param("gas_temperature", "Gas temperature.", unit="degC", symbol="t", hard_min=-20.0, hard_max=300.0),
            positive("dust_load", "Dust in the gas before the filter.", "g/m**3", "c_d"),
            positive("particle_diameter", "Mass median diameter of the dust.", "um", "d_p"),
            positive(
                "material_factor",
                "Factor for the dust: 15 for flour, grain or sawdust, 10 for cement or alumina, 9 for fertilizer or detergent, 6 for activated carbon.",
                "1",
                "A_m",
                hard_max=15.0,
            ),
            Param(
                "service",
                "Venting of a nuisance, collection of a product or cleaning of a process gas.",
                kind="choice",
                choices=("nuisance_venting", "product_collection", "process_gas"),
                required=True,
            ),
            positive(
                "filter_velocity",
                "Chosen filter velocity, instead of the calculated one.",
                "m/min",
                "v_c",
                required=False,
            ),
            positive("bag_diameter", "Outside diameter of a bag.", "mm", "d_b", required=False),
            positive("bag_length", "Length of a bag.", "mm", "l_b", required=False),
        ),
        outputs=(
            Output("cloth_area", "Cloth area needed.", "m**2", "A"),
            Output("ratio_used", "Filter velocity used.", "m/min", "v_f"),
            Output("ratio_calculated", "Filter velocity from the factors.", "m/min", "v_e"),
            Output("dust_flow", "Dust that reaches the filter.", "kg/h", "W_d"),
            Output("bag_area", "Cloth of one bag.", "m**2", "A_b"),
            Output("bags", "Number of bags.", "1", "n_b"),
            Output("actual_velocity", "Filter velocity with this number.", "m/min", "v_a"),
        ),
        formulas=(
            "v_e = 2.878·A_m·B·T^−0.2335·L^−0.06021·(0.7471 + 0.0853·ln d_p) in ft/min, with T in °F, L in gr/ft³ and d_p in µm; the bracket is 0.8 below 3 µm and 1.2 above 100 µm",
            "B = 1.0 nuisance venting, 0.9 product collection, 0.8 process gas",
            "T within 50 and 275 °F, L within 0.05 and 100 gr/ft³",
            "v_f = v_c if given, else v_e; A = Q_g/v_f, W_d = c_d·Q_g",
            "A_b = π·d_b·l_b, n_b = A/A_b rounded up, v_a = Q_g/(n_b·A_b)",
        ),
        assumptions=(
            ("Bags of felt, cleaned by pulses of air while the filter runs, so all bags count."),
            ("The ends of the bags are left out."),
        ),
        limitations=(
            (
                "The size term is tied to dust from 3 to 100 µm; outside of that the source uses the fixed values "
                "0.8 and 1.2."
            ),
            ("Shaker and reverse-air filters work at about half this velocity and need spare compartments."),
            ("The upward gas velocity between the bags needs a separate check with fine and light dust."),
        ),
        sources=(
            BAGHOUSE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-6001",
            "mechanical/S-6003",
            "mechanical/S-6201",
        ),
        formula=_formula,
    )
)
