"""mechanical/P-127 — thermal conductivity of pipe insulation materials against mean temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-127"

NIA_CHART = Source(
    title="National Insulation Association, Insulation Materials Specification Chart (NIA TIC 101, "
    "September 2025): thermal conductivity at mean temperatures and use temperature range for materials to "
    "ASTM C533, C534, C547, C552, C591, C610 and C1728",
    license_status="method_cited",
    note="Read 2026-12-15. The values are held here as our own list, converted to W/(m·K) and °C "
    "(1 Btu·in/(h·ft²·°F) = 0.144228 W/(m·K)). The chart calls its values typical and tells the reader to "
    "confirm with the maker; to our recollection they are the upper limits of the ASTM material "
    "specifications, which were not read. Where the chart gives a range across types (polyisocyanurate) "
    "the higher value is used.",
    url="https://insulation.org/wp-content/uploads/2025/10/NIA-Spec-Chart-NIA-TIC-101-0925.pdf",
)

BTU_IN = 0.144227889  # W/(m·K) per Btu·in/(h·ft²·°F)

# material: (ASTM designation, (use range °F), ((mean temperature °F, k in Btu·in/(h·ft²·°F)), ...))
_RAW = {
    "calcium_silicate": ("C533 Type I", (80.0, 1200.0), ((200.0, 0.45), (400.0, 0.55), (600.0, 0.66))),
    "expanded_perlite": ("C610", (80.0, 1200.0), ((200.0, 0.53), (400.0, 0.64), (600.0, 0.75))),
    "mineral_fiber_pipe": (
        "C547 Types II, III and V",
        (0.0, 1200.0),
        ((75.0, 0.24), (200.0, 0.31), (400.0, 0.45), (600.0, 0.65)),
    ),
    "cellular_glass_pipe": (
        "C552 Type II",
        (-450.0, 800.0),
        ((-100.0, 0.23), (0.0, 0.29), (75.0, 0.34), (200.0, 0.43), (400.0, 0.63)),
    ),
    "polyisocyanurate": (
        "C591 Grade 2",
        (-297.0, 300.0),
        ((-100.0, 0.19), (0.0, 0.22), (75.0, 0.22), (200.0, 0.30)),
    ),
    "elastomeric_foam": ("C534 Grade 1", (-297.0, 220.0), ((-100.0, 0.21), (0.0, 0.26), (75.0, 0.28))),
    "aerogel_pipe": (
        "C1728 Type III Grade 2",
        (75.0, 1200.0),
        ((75.0, 0.16), (200.0, 0.18), (400.0, 0.24), (600.0, 0.33)),
    ),
}


def _to_c(temp_f: float) -> float:
    return (temp_f - 32.0) / 1.8


# material: (ASTM designation, (use range °C), ((mean temperature °C, k in W/(m·K)), ...))
MATERIALS = {
    name: (
        astm,
        (_to_c(use[0]), _to_c(use[1])),
        tuple((_to_c(t), k * BTU_IN) for t, k in points),
    )
    for name, (astm, use, points) in _RAW.items()
}
NAMES = tuple(MATERIALS)


def conductivity(material: str, mean_c: float) -> float:
    """Linear interpolation in the listed points; raises CalcError outside them."""
    points = MATERIALS[material][2]
    low, high = points[0][0], points[-1][0]
    if mean_c < low - 0.06 or mean_c > high + 0.06:  # ends are whole °F, shown to 0.1 °C
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the mean temperature {mean_c:.1f} °C is outside the "
            f"listed range of {material}, {low:.1f} to {high:.1f} °C. No result is returned, because the list "
            "is not extrapolated.",
            hint="The mean temperature is the average of the pipe surface and the outer insulation surface. "
            "Use the maker's conductivity curve outside the listed range.",
        )
    mean_c = min(max(mean_c, low), high)
    for (t0, k0), (t1, k1) in zip(points, points[1:], strict=False):
        if mean_c <= t1 + 1e-9:
            return k0 + (k1 - k0) * (mean_c - t0) / (t1 - t0)
    return points[-1][1]


def _formula(v, ctx):
    material = v["material"]
    mean, hot, cold = v["mean_temperature"], v["hot_temperature"], v["cold_temperature"]
    if mean is not None:
        if hot is not None or cold is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give either mean_temperature or hot_temperature with cold_temperature, not both.",
                hint="Remove one of the two.",
            )
    else:
        if hot is None or cold is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give mean_temperature, or both hot_temperature and cold_temperature.",
                hint="The mean temperature is the average of the two insulation surface temperatures.",
            )
        mean = 0.5 * (hot + cold)
    astm, use, _ = MATERIALS[material]
    k = conductivity(material, mean)
    extreme = [t for t in (hot, cold) if t is not None]
    if any(t < use[0] - 1e-9 or t > use[1] + 1e-9 for t in extreme):
        ctx.warn(
            "outside_use_temperature",
            f"A surface temperature is outside the use range of {material} listed in the chart, "
            f"{use[0]:.0f} to {use[1]:.0f} °C.",
        )
    ctx.warn(
        "material_specification",
        f"Values are for ASTM {astm}; listed use range {use[0]:.0f} to {use[1]:.0f} °C.",
    )
    return {"thermal_conductivity": k, "mean_temperature_used": mean}


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thermal conductivity against temperature",
        version="1.1.0",
        summary=(
            "Thermal conductivity of common pipe insulation materials at the mean insulation temperature: "
            "calcium silicate, expanded perlite, mineral fibre, cellular glass, polyisocyanurate, elastomeric "
            "foam and aerogel. Specification-level values for heat loss and thickness calculations."
        ),
        keywords=(
            "insulation thermal conductivity",
            "k value",
            "calcium silicate",
            "mineral wool",
            "cellular glass",
            "PIR",
            "aerogel",
            "ASTM C547",
            "保温材料导热系数",
            "岩棉",
            "硅酸钙",
        ),
        inputs=(
            Param(
                "material",
                "Insulation material. No default.",
                kind="choice",
                choices=NAMES,
            ),
            Param(
                "mean_temperature",
                "Mean temperature of the insulation layer. Give this, or the two surface temperatures.",
                unit="degC",
                symbol="T_m",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "hot_temperature",
                "Temperature of the insulation surface on the pipe (for cold service, the warm outer surface).",
                unit="degC",
                symbol="T_1",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "cold_temperature",
                "Temperature of the other insulation surface.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thermal_conductivity", "Thermal conductivity at the mean temperature.", "W/(m*K)", "λ"),
            Output("mean_temperature_used", "Mean temperature used.", "degC", "T_m", intermediate=True),
        ),
        formulas=(
            "T_m = (T_1 + T_2)/2",
            "λ = λ_i + (λ_(i+1) − λ_i)·(T_m − T_i)/(T_(i+1) − T_i)",
        ),
        assumptions=(
            "Straight-line interpolation between the listed mean temperatures; no extrapolation.",
            "Dry, new material installed without gaps or compression.",
        ),
        limitations=(
            "Specification-level values, not a product's tested curve; products are usually somewhat better. "
            "Use the maker's data for a final design.",
            "Moisture, ageing of foam blowing agents, joints and supports raise the effective conductivity in "
            "service; none of that is included.",
            "The list is not extrapolated. Listed mean temperatures: "
            + "; ".join(f"{name} {pts[0][0]:.0f} to {pts[-1][0]:.0f} °C" for name, (_a, _u, pts) in MATERIALS.items())
            + ". A material may be usable outside its listed points.",
        ),
        sources=(NIA_CHART,),
        related=("mechanical/P-802", "mechanical/P-803", "mechanical/P-804", "mechanical/P-805"),
        formula=_formula,
    )
)
