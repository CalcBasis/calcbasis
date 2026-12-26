"""mechanical/U-6201 — bubbles in a fluidized bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import exp_or_zero, nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-6201"


FLUID_BED = Source(
    title="Elements of Chemical Reaction Engineering, web chapter on fluidized bed reactors",
    publisher="H. S. Fogler, University of Michigan",
    license_status="method_cited",
    section="Equations R12.3-12 to R12.3-41, example R12-2",
    url="https://public.websites.umich.edu/~elements/12chap/html/FluidizedBed.pdf",
    note="Read as extracted text for the equations by Davidson and Harrison, Mori and Wen and Kunii and Levenspiel and "
    "for the numbers of the example, which are used as a verification case.",
)
GRAVITY = 980.665  # cm/s²


def _formula(v, ctx):
    # The relations of the source hold in cm and s.
    fast, slow, eps = 100.0 * v["gas_velocity"], 100.0 * v["minimum_velocity"], v["minimum_porosity"]
    wide, alpha = 100.0 * v["bed_diameter"], v["wake_share"]
    excess = fast - slow
    if excess <= 0.0:
        raise scope_error(CALC_ID, "the gas is too slow to fluidize the bed.", "Check gas_velocity.")
    flow = math.pi * wide**2 / 4.0 * excess
    largest = 0.652 * flow**0.4
    first = 0.00376 * excess**2 if v["holes"] is None else 0.347 * (flow / v["holes"]) ** 0.4
    if first > largest:
        first = largest
        ctx.warn("first_bubbles", "The formula gives first bubbles above the largest size; the largest size is used.")
    size = largest - (largest - first) * exp_or_zero(-30.0 * v["height"] / wide)
    single = 0.71 * math.sqrt(GRAVITY * size)
    rise = excess + single
    if rise <= slow * (1.0 + alpha):
        raise scope_error(CALC_ID, "the bubbles are slower than the gas.", "The bubbling bed model does not hold.")
    share = excess / (rise - slow * (1.0 + alpha))
    emulsion = 1.0 - share * (1.0 + alpha)
    if emulsion <= 0.0:
        raise scope_error(CALC_ID, "the bubbles would fill the bed.", "Bubbling bed model: lower the gas velocity.")
    down = alpha * share * rise / emulsion
    out = {
        "bubble_diameter": size / 100.0,
        "first_diameter": first / 100.0,
        "largest_diameter": largest / 100.0,
        "single_velocity": single / 100.0,
        "bubble_velocity": rise / 100.0,
        "bubble_share": share,
        "emulsion_share": emulsion,
        "solids_velocity": down / 100.0,
        "emulsion_velocity": (slow / eps - down) / 100.0,
        "bed_porosity": 1.0 - (1.0 - share) * (1.0 - eps),
    }
    if single > slow / eps:
        cloud = (1.0 - eps) * (3.0 * slow / eps / (single - slow / eps) + alpha)
        rest = (1.0 - eps) * (1.0 - share) / share - cloud - v["bubble_solids"]
        if rest > 0.0:
            out |= {"cloud_solids": cloud, "emulsion_solids": rest}
    else:
        ctx.warn("no_clouds", "The gas in the emulsion is faster than the bubbles: there are no clouds.")
    if v["diffusivity"] is not None:
        d = v["diffusivity"]
        out["exchange_cloud"] = 4.5 * slow / size + 5.85 * math.sqrt(d) * GRAVITY**0.25 / size**1.25
        out["exchange_emulsion"] = 6.77 * math.sqrt(eps * d * rise / size**3)
    if size > wide / 2.0:
        ctx.warn("slugging", "The bubbles are wider than half the bed: slugs may form.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bubbles in a fluidized bed: size, velocity, share and gas exchange",
        version="1.0.0",
        summary=(
            "Diameter and velocity of the bubbles in a bubbling fluidized bed at a height above the distributor, "
            "the share of the bed that they and the emulsion take up, and the exchange of gas between bubble, "
            "cloud and emulsion."
        ),
        keywords=(
            "fluidized bed bubbles",
            "bubble diameter Mori Wen",
            "bubble rise velocity",
            "Kunii Levenspiel",
            "bubble fraction",
            "gas interchange coefficient",
            "流化床气泡",
            "气泡直径",
            "气泡上升速度",
            "乳化相",
            "气泡晕",
            "气体交换系数",
            "鼓泡流化床",
        ),
        inputs=(
            positive("gas_velocity", "Superficial velocity of the gas in the empty bed.", "m/s", "u_0"),
            positive("minimum_velocity", "Superficial velocity at minimum fluidization (see S-6302).", "m/s", "u_mf"),
            Param(
                "minimum_porosity",
                "Porosity at minimum fluidization.",
                unit="1",
                symbol="ε_mf",
                hard_min=0.3,
                hard_max=0.9,
            ),
            positive("bed_diameter", "Diameter of the bed.", "m", "D_t"),
            nonnegative(
                "height",
                "Height above the distributor at which the bubbles are wanted; half the height of the bed for a mean.",
                "m",
                "h",
            ),
            positive(
                "holes",
                "Number of holes of a perforated distributor.",
                "1",
                "n_d",
                required=False,
                default_reason="porous plate",
            ),
            Param(
                "wake_share",
                "Volume of the wake over volume of the bubble.",
                unit="1",
                symbol="α_w",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=0.4,
                default_reason="typical value of the source, which gives 0.25 to 1 by the particle size",
            ),
            positive(
                "diffusivity",
                "Diffusivity of the reactant in the gas, for the exchange.",
                "cm**2/s",
                "D_g",
                required=False,
            ),
            Param(
                "bubble_solids",
                "Volume of the solids inside the bubbles over volume of the bubbles.",
                unit="1",
                symbol="γ_b",
                hard_min=0.0,
                hard_max=0.05,
                required=False,
                default=0.005,
                default_reason="typical value of the source, range 0.001 to 0.01",
            ),
        ),
        outputs=(
            Output("bubble_diameter", "Diameter of the bubbles at the height.", "m", "d_b"),
            Output("first_diameter", "Diameter at the distributor.", "m", "d_0"),
            Output("largest_diameter", "Diameter that the bubbles would reach in the end.", "m", "d_m"),
            Output("single_velocity", "Rise velocity of a single bubble.", "m/s", "u_br"),
            Output("bubble_velocity", "Rise velocity of the bubbles in the bed.", "m/s", "u_b"),
            Output("bubble_share", "Share of the bed taken up by bubbles.", "1", "δ"),
            Output("emulsion_share", "Share of the emulsion without bubbles and wakes.", "1", "f_e"),
            Output("solids_velocity", "Velocity of the solids downwards in the emulsion.", "m/s", "u_s"),
            Output("emulsion_velocity", "Velocity of the gas in the emulsion, upwards if positive.", "m/s", "u_e"),
            Output("bed_porosity", "Porosity of the bubbling bed.", "1", "ε"),
            Output("exchange_cloud", "Exchange from bubble to cloud, per volume of bubble.", "1/s", "K_bc"),
            Output("exchange_emulsion", "Exchange from cloud to emulsion, per volume of bubble.", "1/s", "K_ce"),
            Output("cloud_solids", "Solids in cloud and wake per volume of bubble.", "1", "γ_c"),
            Output("emulsion_solids", "Solids in the emulsion per volume of bubble.", "1", "γ_e"),
        ),
        formulas=(
            (
                "d_m = 0.652·[A·(u_0 − u_mf)]^0.4, d_0 = 0.00376·(u_0 − u_mf)² (porous) or 0.347·[A·(u_0 − "
                "u_mf)/n_d]^0.4, in cm and s"
            ),
            "d_b = d_m − (d_m − d_0)·exp(−0.3·h/D_t)",
            "u_br = 0.71·√(g·d_b), u_b = u_0 − u_mf + u_br",
            "δ = (u_0 − u_mf)/[u_b − u_mf·(1 + α_w)], f_e = 1 − δ − α_w·δ, ε = 1 − (1 − δ)·(1 − ε_mf)",
            "u_s = α_w·δ·u_b/f_e, u_e = u_mf/ε_mf − u_s",
            "K_bc = 4.5·u_mf/d_b + 5.85·D_g^0.5·g^0.25/d_b^1.25, K_ce = 6.77·√(ε_mf·D_g·u_b/d_b³)",
            "γ_c = (1 − ε_mf)·[3·(u_mf/ε_mf)/(u_br − u_mf/ε_mf) + α_w], γ_e = (1 − ε_mf)·(1 − δ)/δ − γ_c − γ_b",
        ),
        assumptions=(
            (
                "Bubbling bed of small particles: the bubbles rise faster than the gas in the emulsion, and the "
                "emulsion stays at minimum fluidization."
            ),
            "All bubbles at a height have the same size.",
        ),
        limitations=(
            "Bubbles wider than about half the bed fill it (slugging); the relations then do not hold.",
            "The size of the bubbles in beds with tubes or baffles is smaller.",
            "Very fine, cohesive or very coarse particles behave in another way.",
        ),
        sources=(
            FLUID_BED,
            own("Balance of the solids", "The solids carried up in the wakes come down in the emulsion."),
        ),
        related=(
            "mechanical/S-6302",
            "mechanical/U-3101",
        ),
        formula=_formula,
    )
)
