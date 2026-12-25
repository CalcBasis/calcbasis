"""mechanical/H-2205 — depth of freezing or thawing of layered ground."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error
from ._ground import AHTT_ICE, BERGGREN, DAY, DURATION, GROUND_OFFSET, INDEX, SOLID_HEAT, UFC_COLD, depth_factor, soil

CALC_ID = "mechanical/H-2205"


def _march(v, corrected: bool):
    """Layer of the front, depth in it, depth, index and resistance above it, and its factor; None below the layers."""
    step = v["surface_index"] / v["duration"]
    ratio = v["ground_offset"] / step
    above = used = resistance = latent_sum = capacity_sum = 0.0

    def state(x, row, latent, capacity):
        """Index that brings the front to the depth x of this layer, and λ there."""
        if latent == 0.0:
            return 0.0, 1.0
        mean = (latent_sum + latent * x) / (capacity_sum + capacity * x)
        factor = depth_factor(ratio, step / mean) if corrected else 1.0
        return latent * x / factor**2 * (resistance + x / row["conductivity"] / 2.0) / DAY, factor

    for number, row in enumerate(v["layers"], start=1):
        own = soil(row["dry_density"], row["water_content"], v["solid_specific_heat"])
        d = row["thickness"]
        whole = state(d, row, *own)[0]
        if used + whole >= v["surface_index"]:
            low, high = 0.0, d
            for _ in range(80):
                middle = (low + high) / 2.0
                short = used + state(middle, row, *own)[0] < v["surface_index"]
                low, high = (middle, high) if short else (low, middle)
            return number, high, above, used, resistance, state(high, row, *own)[1]
        above, used, resistance = above + d, used + whole, resistance + d / row["conductivity"]
        latent_sum, capacity_sum = latent_sum + own[0] * d, capacity_sum + own[1] * d
    return None


def _formula(v, ctx):
    found, simple = _march(v, True), _march(v, False)
    if found is None:
        raise scope_error(CALC_ID, "the front passes through all layers.", "Make the last layer thicker.")
    number, x, above, used, resistance, factor = found
    out = {
        "depth": above + x,
        "front_layer": number,
        "depth_in_layer": x,
        "index_above": used,
        "depth_factor": factor,
        "resistance_above": resistance,
    }
    if simple is not None:
        out["stefan_depth"] = simple[2] + simple[1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Depth of frost or thaw under pavement, insulation and layered soil",
        version="1.0.0",
        summary=(
            "Depth to which a season freezes or thaws ground of several layers, dry ones such as asphalt and "
            "insulation boards included, with the index that each design leaves for the ground below."
        ),
        keywords=(
            "frost depth layered soil",
            "frost depth under pavement",
            "insulated pavement frost",
            "multilayer Berggren",
            "frost protection insulation",
            "多层土冻结深度",
            "路面下冻深",
            "保温板防冻",
            "道路冻深",
            "分层土融化深度",
        ),
        inputs=(
            Param(
                "layers",
                "Layers from the surface down; the last one has to reach below the frost.",
                kind="table",
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "d_i"),
                    positive(
                        "conductivity", "Thermal conductivity in the state the layer changes to.", "W/(m*K)", "k_i"
                    ),
                    positive("dry_density", "Dry density.", "kg/m**3", "ρ_i"),
                    Param(
                        "water_content",
                        "Water that freezes or thaws, over the dry mass; 0 for dry layers.",
                        unit="1",
                        symbol="w_i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=10,
            ),
            INDEX,
            DURATION,
            GROUND_OFFSET,
            SOLID_HEAT,
        ),
        outputs=(
            Output("depth", "Depth of freezing or thawing below the surface.", "m", "X"),
            Output("stefan_depth", "Depth from latent heat alone.", "m", "X_0"),
            Output("front_layer", "Number of the layer in which the front stops.", "1", "n"),
            Output("depth_in_layer", "Depth of the front in that layer.", "m", "x_n"),
            Output("index_above", "Index used up by the layers above it.", "K*day", "I_o"),
            Output("depth_factor", "Factor λ at the front.", "1", "λ_n"),
            Output("resistance_above", "Thermal resistance of the layers above it.", "m**2*K/W", "R_o"),
        ),
        formulas=(
            "L_i = ρ_i·w_i·333.3 kJ/kg, C_i = ρ_i·(c_s + w_i·3160 J/(kg·K)), R_i = d_i/k_i",
            ("L_m, C_m: means of L_i and C_i from the surface to the bottom of layer i or to the front, by thickness"),
            "Δt_s = I_s/τ, α = Δt_0/Δt_s, μ = C_m·Δt_s/L_m, λ_i = λ(α, μ) as in mechanical/H-2204",
            "I_i = L_i·d_i/λ_i²·(ΣR_above + R_i/2), I_o = Σ I_i of the layers above the front",
            "L_n·x_n/λ_n²·(R_o + x_n/(2·k_n)) = I_s − I_o, X = Σ d_above + x_n",
            "X_0: the same with λ = 1",
        ),
        assumptions=(
            "The surface keeps the mean temperature of the season; heat flows straight up or down.",
            "The solids of all layers have the same specific heat; its effect is small.",
        ),
        limitations=(
            (
                "Heat that flows in below the edge of an insulated strip is not covered: carry the insulation well "
                "past the edge."
            ),
            "Clays keep part of their water unfrozen: count only the water that freezes.",
            "Design depths follow the national code and local records, which come first.",
        ),
        sources=(
            BERGGREN,
            UFC_COLD,
            AHTT_ICE,
        ),
        related=(
            "mechanical/H-2204",
            "mechanical/H-2206",
            "mechanical/H-2208",
        ),
        formula=_formula,
    )
)
