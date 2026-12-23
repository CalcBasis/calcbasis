"""mechanical/S-3008 — fibre bed that joins small droplets in a liquid."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FIBRE_COALESCER, positive

CALC_ID = "mechanical/S-3008"

# medium: share of solids, efficiency constant, fibre diameter in µm, smallest droplet in µm
MEDIA = {
    "fiberglass_co_knit": (0.027, 0.02, 8.9, 4.5),
    "fiberglass_mat": (0.037, 0.04, 8.9, 4.5),
    "polyester_co_knit": (0.021, 0.07, 24.0, 12.5),
    "teflon_co_knit": (0.019, 0.07, 21.0, 11.0),
    "wire_wool": (0.028, 0.40, 50.0, 22.0),
    "knitted_mesh": (0.014, 0.60, 152.0, 79.0),
}
GPM_FT2 = 0.003785411784 * 60.0 / 0.3048**2


def _formula(v, ctx):
    alpha, constant, fibre, smallest = MEDIA[v["medium"]]
    x = v["droplet_size"] / fibre
    kuwabara = -0.5 * math.log(alpha) - 0.25 * alpha**2 + alpha - 0.75
    single = constant * (1.0 - alpha) * x**2 / (kuwabara * (1.0 + x))
    rate = 4.0 * single * alpha / (math.pi * fibre * 1e-3 * (1.0 - alpha))
    depth = -math.log1p(-v["efficiency"]) / rate
    chosen = depth if v["depth"] is None else v["depth"]
    area = v["flow"] / v["flux"]
    out = {
        "kuwabara_factor": kuwabara,
        "fibre_efficiency": single,
        "least_depth": depth,
        "face_area": area,
        "face_diameter": math.sqrt(4.0 * area / math.pi) * 1000.0,
        "medium_volume": area * chosen / 1000.0,
        "removed_share": -math.expm1(-rate * chosen),
        "smallest_droplet": smallest,
    }
    if v["droplet_size"] < smallest:
        ctx.warn("droplet_too_small", "The droplet is smaller than this medium is meant for; take finer fibres.")
    if out["removed_share"] < v["efficiency"] * (1.0 - 1e-9):
        ctx.warn("too_thin", "The bed is too thin for the wanted share of droplets.")
    if not 7.5 * GPM_FT2 <= v["flux"] <= 45.0 * GPM_FT2:
        ctx.warn("unusual_flux", "The flow per area is outside the usual 18.3 to 110 m/h of these media.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fibre coalescer for droplets in a liquid: depth and area",
        version="1.0.0",
        summary=(
            "Depth and face area of a bed of fibres that catches small droplets of one liquid in another, such as "
            "water in oil or fuel, so that they join and then settle. Media data of one maker."
        ),
        keywords=(
            "liquid liquid coalescer",
            "fibre bed coalescer",
            "coalescer element depth",
            "water in fuel coalescer",
            "co-knit mesh coalescer",
            "haze removal",
            "聚结器",
            "聚结滤芯",
            "纤维床聚结器",
            "液液聚结",
            "油中除水",
            "聚结床厚度",
        ),
        inputs=(
            Param(
                "medium",
                "Medium with its smallest droplet: fiberglass_co_knit and fiberglass_mat 4.5 µm, teflon_co_knit 11 µm, polyester_co_knit 12.5 µm, wire_wool 22 µm, knitted_mesh 79 µm.",
                kind="choice",
                choices=(
                    "fiberglass_co_knit",
                    "fiberglass_mat",
                    "polyester_co_knit",
                    "teflon_co_knit",
                    "wire_wool",
                    "knitted_mesh",
                ),
                required=True,
            ),
            positive("flow", "Flow of both liquids together.", "m**3/h", "Q"),
            positive("droplet_size", "Smallest droplet that the bed has to catch.", "µm", "d", hard_max=1000.0),
            Param(
                "efficiency",
                "Share of these droplets that has to be caught.",
                unit="1",
                symbol="η",
                hard_min=0.01,
                hard_max=0.999999,
                required=False,
                default=0.999,
                default_reason="value of the source",
            ),
            positive(
                "flux",
                "Flow per face area. Usual 18.3 to 110 m³/h per m².",
                "m/h",
                "u",
                required=False,
                default=64.0,
                default_reason="middle of the usual range, 26 gpm/ft²",
            ),
            positive("depth", "Depth of an existing or chosen bed.", "mm", "L_g", required=False),
        ),
        outputs=(
            Output("kuwabara_factor", "Kuwabara factor of the bed.", "1", "K_w"),
            Output("fibre_efficiency", "Efficiency of a single fibre.", "1", "η_D"),
            Output("least_depth", "Depth that catches the wanted share.", "mm", "L"),
            Output("face_area", "Face area of the bed.", "m**2", "A"),
            Output("face_diameter", "Diameter of a round bed with this area.", "mm", "D_f"),
            Output("medium_volume", "Volume of the medium.", "m**3", "V"),
            Output("removed_share", "Share of the droplets caught by the bed.", "1", "η_L"),
            Output("smallest_droplet", "Smallest droplet for which the medium is meant.", "µm", "d_0"),
        ),
        formulas=(
            "K_w = −0.5·ln α − 0.25·α² + α − 0.75",
            "η_D = E·(1 − α)·(d/d_F)²/[K_w·(1 + d/d_F)]",
            "L = −π·d_F·(1 − α)·ln(1 − η)/(4·η_D·α)",
            "A = Q/u, D_f = (4·A/π)^0.5, V = A·L",
            "η_L = 1 − exp[−4·η_D·α·L/(π·d_F·(1 − α))]",
        ),
        assumptions=(
            ("The droplets touch the fibres by following the stream (direct interception) and stay there."),
            ("α, E and d_F are the share of solids, the constant and the fibre diameter of the medium."),
        ),
        limitations=(
            ("The joined droplets need room to settle behind the bed, see mechanical/S-3002."),
            ("Solids block fine fibres; a filter in front is usual. Surfactants can stop the droplets from joining."),
            ("The media are those of one maker. Others differ, so ask for a test with the real liquids."),
        ),
        sources=(FIBRE_COALESCER,),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3002",
            "mechanical/S-3006",
        ),
        formula=_formula,
    )
)
