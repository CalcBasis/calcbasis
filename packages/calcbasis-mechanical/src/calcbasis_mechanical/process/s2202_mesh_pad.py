"""mechanical/S-2202 — wet pressure drop and droplet collection of a mesh pad."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MESH_PAD, positive

CALC_ID = "mechanical/S-2202"


def _formula(v, ctx):
    u, solid = v["gas_velocity"], 1.0 - v["void_fraction"]
    wire, thick = v["wire_diameter"] / 1000.0, v["pad_thickness"] / 1000.0
    gradient = 0.002357 * solid**0.375798 * u**0.81317 * wire**-1.56114147
    caught = 0.858352 * wire**-0.28264 * solid**0.099625 * u**0.106878 * (v["droplet_diameter"] / 1000.0) ** 0.383197
    return {
        "pressure_drop": gradient * thick,
        "pressure_gradient": gradient,
        "efficiency": min(caught, 1.0),
        "specific_area": 4.0 * solid / wire,
        "carried_share": 1.0 - min(caught, 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mesh pad demister: wet pressure drop and droplets caught",
        version="1.0.0",
        summary=(
            "Pressure loss of a wire mesh mist eliminator that is loaded with liquid, and the share of large "
            "droplets it catches, from tests on knitted pads. With the wire surface per volume of the pad."
        ),
        keywords=(
            "demister pressure drop",
            "mesh pad pressure loss",
            "mist eliminator efficiency",
            "wire mesh demister",
            "knitted mesh separator",
            "droplet collection efficiency",
            "除沫器压降",
            "丝网除沫器压降",
            "除沫效率",
            "丝网比表面积",
            "捕沫器",
        ),
        inputs=(
            positive(
                "gas_velocity",
                "Gas velocity on the face of the pad.",
                "m/s",
                "v_g",
                soft_min=0.98,
                soft_max=7.5,
                range_reason="velocities in the tests",
            ),
            Param(
                "void_fraction",
                "Void fraction of the pad.",
                symbol="ε",
                hard_min=0.5,
                hard_max=0.999,
                soft_min=0.974,
                soft_max=0.99,
                range_reason="pads of 80 to 208 kg/m³ in the tests",
            ),
            positive(
                "wire_diameter",
                "Diameter of the wire.",
                "mm",
                "d_w",
                soft_min=0.2,
                soft_max=0.32,
                range_reason="wires in the tests",
            ),
            positive(
                "pad_thickness",
                "Thickness of the pad in the direction of the gas.",
                "mm",
                "H",
                soft_min=100.0,
                soft_max=200.0,
                range_reason="pads in the tests",
            ),
            positive(
                "droplet_diameter",
                "Diameter of the droplets.",
                "mm",
                "d",
                required=False,
                default=1.0,
                default_reason="the smallest droplets of the tests",
                soft_min=1.0,
                soft_max=5.0,
                range_reason="droplets in the tests",
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure loss of the wet pad.", "Pa", "Δp"),
            Output("pressure_gradient", "Pressure loss per metre of thickness.", "Pa/m", "G_w"),
            Output("efficiency", "Share of these droplets that is caught.", "1", "η"),
            Output("carried_share", "Share of these droplets that passes.", "1", "x_c"),
            Output("specific_area", "Surface of the wire per volume of the pad.", "m**2/m**3", "a"),
        ),
        formulas=(
            "G_w = 0.002357·(1 − ε)^0.375798·v_g^0.81317·d_w^−1.56114147, in Pa/m, m/s and m",
            "Δp = G_w·H",
            "η = 0.858352·d_w^−0.28264·(1 − ε)^0.099625·v_g^0.106878·d^0.383197 ≤ 1, x_c = 1 − η",
            "a = 4·(1 − ε)/d_w",
        ),
        assumptions=(
            ("Pads of knitted steel wire, evenly wetted, with upward flow; tests with water droplets of 1 to 5 mm."),
        ),
        limitations=(
            ("The droplets of the tests are large. For mist below 1 mm use the data of the maker of the pad."),
            ("Density of the gas and liquid load do not enter; the relation is a fit to one set of tests."),
            ("The gas velocity must stay below the limit in mechanical/S-1003, or the pad floods."),
        ),
        sources=(MESH_PAD,),
        related=(
            "mechanical/S-1003",
            "mechanical/S-2001",
        ),
        formula=_formula,
    )
)
