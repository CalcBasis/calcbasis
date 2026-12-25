"""mechanical/H-2303 — plate of phase change material with constant heat flux."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PCM_HANDBOOK, own, positive, temperature

CALC_ID = "mechanical/H-2303"


PCM_PLATE = own(
    "Melting of a layer under constant heat flux",
    "Derived from the balance of latent heat with quasi-steady conduction through the melt, with the filler in "
    "parallel; the best share follows from the maximum of (1 − φ)·k_e.",
)


def _formula(v, ctx):
    share, metal, k = v["filler_share"], v["filler_conductivity"], v["conductivity"]
    if share > 0.0 and metal is None:
        raise CalcError("missing_input", f"{CALC_ID}: a filler needs filler_conductivity.", hint="Or leave it out.")
    effective = share * metal + (1.0 - share) * k if share else k
    flux, s = v["heat_flux"], v["layer_thickness"] / 1000.0
    latent = (1.0 - share) * v["density"] * v["latent_heat"] * 1000.0  # J/m³
    rise = flux * s / effective
    out = {
        "melting_time": latent * s / flux / 60.0,
        "plate_temperature": v["melting_temperature"] + rise,
        "temperature_rise": rise,
        "effective_conductivity": effective,
        "heat_per_area": latent * s / 1000.0,
    }
    if metal is not None and metal > k:
        out["best_filler_share"] = max(0.5 - k / (2.0 * (metal - k)), 0.0)
    if v["allowed_rise"] is not None:
        thickness = effective * v["allowed_rise"] / flux
        out["allowed_thickness"] = 1000.0 * thickness
        out["allowed_time"] = latent * thickness / flux / 60.0
        if rise > v["allowed_rise"]:
            ctx.warn("too_hot", "The plate passes the permitted temperature before the layer has melted.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling plate with phase change material: melting time and base temperature",
        version="1.0.0",
        summary=(
            "How long a flat layer of phase change material absorbs a constant heat flux, how hot the heated "
            "plate gets, and what a metal filler such as fins, foam or honeycomb brings: electronics with short "
            "duty, battery packs, spacecraft."
        ),
        keywords=(
            "PCM heat sink",
            "phase change thermal control",
            "melting time constant heat flux",
            "PCM honeycomb filler",
            "electronics transient cooling PCM",
            "相变散热器",
            "相变材料温控",
            "恒热流熔化时间",
            "泡沫金属相变材料",
            "电池相变冷却",
        ),
        inputs=(
            positive("heat_flux", "Heat flux into the heated plate while it works.", "W/m**2", "q"),
            positive("layer_thickness", "Thickness of the layer of material.", "mm", "s"),
            temperature("melting_temperature", "Melting temperature.", "t_m"),
            positive("conductivity", "Thermal conductivity of the liquid material.", "W/(m*K)", "k"),
            positive("density", "Density of the material.", "kg/m**3", "ρ"),
            positive("latent_heat", "Latent heat of fusion.", "kJ/kg", "r"),
            Param(
                "filler_share",
                "Share of the layer taken by a filler that runs from plate to plate.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_max=0.95,
                default=0.0,
                default_reason="no filler",
            ),
            positive("filler_conductivity", "Thermal conductivity of the filler.", "W/(m*K)", "k_f", required=False),
            positive(
                "allowed_rise",
                "Permitted temperature of the plate above melting.",
                "delta_degC",
                "Δt_a",
                required=False,
            ),
        ),
        outputs=(
            Output("melting_time", "Time until all of the material has melted.", "min", "τ"),
            Output("plate_temperature", "Temperature of the heated plate at that moment.", "degC", "t_p"),
            Output("temperature_rise", "Its rise above the melting temperature.", "delta_degC", "Δt"),
            Output("effective_conductivity", "Conductivity of layer and filler together.", "W/(m*K)", "k_e"),
            Output("heat_per_area", "Latent heat of the layer per area.", "kJ/m**2", "q_A"),
            Output("best_filler_share", "Filler share that stores the most heat for a permitted rise.", "1", "φ_b"),
            Output("allowed_thickness", "Greatest thickness for the rise permitted.", "mm", "s_a"),
            Output("allowed_time", "Melting time of that thickness.", "min", "τ_a"),
        ),
        formulas=(
            "k_e = φ·k_f + (1 − φ)·k",
            "q_A = (1 − φ)·ρ·r·s, τ = q_A/q",
            "Δt = q·s/k_e, t_p = t_m + Δt",
            "φ_b = 1/2 − k/(2·(k_f − k)), at least 0",
            "s_a = k_e·Δt_a/q, τ_a = (1 − φ)·ρ·r·s_a/q",
        ),
        assumptions=(
            (
                "The layer starts at its melting temperature and melts evenly from the heated plate; the other side "
                "is insulated."
            ),
            (
                "Heat passes the melt by conduction; heat that warms melt, filler and plate is left out, which is on "
                "the safe side."
            ),
        ),
        limitations=(
            (
                "The filler has to be so fine that it and the material beside it have the same temperature; coarse "
                "fins need a finer model."
            ),
            "Convection in the melt lowers the temperature of the plate; voids left by freezing raise it.",
        ),
        sources=(
            PCM_PLATE,
            PCM_HANDBOOK,
        ),
        related=(
            "mechanical/H-2301",
            "mechanical/H-2201",
            "mechanical/H-2001",
        ),
        formula=_formula,
    )
)
