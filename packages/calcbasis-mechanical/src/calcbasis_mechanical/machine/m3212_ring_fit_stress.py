"""mechanical/M-3212 — stress in a bearing ring from its fit and the clearance it costs."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-3212"
LAME = Source(
    title="Two rings pressed into each other (Lamé)",
    license_status="own_derivation",
    note="The bearing ring is a plain cylinder between its fitting diameter and the diameter of the race. The pressure of the fit follows from the "
    "displacements of both parts; the race of an inner ring grows by 2·p·d²·D/[E·(D² − d²)], that of an outer ring shrinks alike.",
)


def _formula(v, ctx):
    seat, race, far = v["seat_diameter"], v["race_diameter"], v["mating_diameter"]
    inner = v["ring"] == "inner"
    if inner and not (race > seat and (far or 0.0) < seat):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not fit an inner ring on a shaft.",
            hint="race_diameter has to be above and the bore of the shaft (mating_diameter) below seat_diameter.",
        )
    if not inner:
        if far is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an outer ring needs the outside diameter of the housing.",
                hint="Give it as mating_diameter. For a thick housing give a large value, such as three times the seat.",
            )
        if not race < seat < far:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the diameters do not fit an outer ring in a housing.",
                hint="race_diameter has to be below and mating_diameter above seat_diameter.",
            )
    ring_e, mate_e = v["elastic_modulus"], v["mating_modulus"] or v["elastic_modulus"]
    ring_nu, mate_nu = v["poisson_ratio"], v["poisson_ratio"] if v["mating_poisson"] is None else v["mating_poisson"]
    outer, bore = (race, far or 0.0) if inner else (far, race)
    hub = (outer**2 + seat**2) / (outer**2 - seat**2)
    shaft = (seat**2 + bore**2) / (seat**2 - bore**2)
    if inner:
        give = (hub + ring_nu) / ring_e + (shaft - mate_nu) / mate_e
    else:
        give = (hub + mate_nu) / mate_e + (shaft - ring_nu) / ring_e
    given = exactly_one(CALC_ID, v, "interference", "ring_stress")
    # largest hoop stress of the ring per fit pressure: at the seat of an inner ring, at the race of an outer ring
    peak = hub if inner else 2.0 * seat**2 / (seat**2 - race**2)
    if given == "interference":
        pressure = v["interference"] / 1e3 / (seat * give)
    else:
        pressure = v["ring_stress"] / peak
    wall = abs(race**2 - seat**2)
    at_race = 2.0 * pressure * seat**2 / wall
    change = at_race * race / ring_e
    out = {
        "fit_pressure": pressure,
        "hoop_stress": pressure * peak,
        "race_stress": at_race if inner else -at_race,
        "race_change": 1e3 * change,
        "interference_used": 1e3 * pressure * seat * give,
        "clearance_share": 100.0 * change / (pressure * seat * give),
    }
    if v["clearance"] is not None:
        out["clearance_left"] = v["clearance"] - out["race_change"]
        if out["clearance_left"] < 0.0:
            ctx.warn(
                "no_clearance",
                "The fit uses up the whole clearance. Take a bearing with more clearance or a lighter fit.",
            )
    if v["allowable_stress"] is not None:
        out["utilization"] = 100.0 * out["hoop_stress"] / v["allowable_stress"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("stress_too_high", "The ring is stressed too much by the fit and may crack.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing ring stress and clearance loss from an interference fit",
        version="1.0.0",
        summary="Hoop stress in the inner or outer ring of a rolling bearing from its press fit, the fit pressure, and how much the race "
        "grows or shrinks, which is lost bearing clearance.",
        keywords=(
            "bearing ring hoop stress",
            "inner ring press fit",
            "clearance reduction by fit",
            "race expansion",
            "bearing interference",
            "轴承内圈应力",
            "套圈应力",
            "过盈配合游隙减小",
            "滚道膨胀",
            "轴承配合",
            "内圈胀大",
        ),
        inputs=(
            Param(
                "ring",
                "inner: inner ring on a shaft. outer: outer ring in a housing.",
                kind="choice",
                symbol="ring",
                choices=("inner", "outer"),
            ),
            positive(
                "seat_diameter", "Fitting diameter: bore of the inner ring or outside of the outer ring.", "mm", "d"
            ),
            positive(
                "race_diameter",
                "Mean diameter of the ring at the race side: groove and shoulders averaged.",
                "mm",
                "D_r",
            ),
            Param(
                "mating_diameter",
                "Bore of a hollow shaft (left out: solid), or outside diameter of the housing.",
                unit="mm",
                symbol="D_m",
                required=False,
                hard_min=0.0,
            ),
            optional(
                "interference", "Interference that works, on the diameter, after the surfaces have settled.", "um", "δ"
            ),
            optional("ring_stress", "Hoop stress of the ring, to find the interference for it.", "MPa", "σ_g"),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the ring.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional(
                "mating_modulus", "Modulus of elasticity of shaft or housing. Left out: as the ring.", "MPa", "E_m"
            ),
            Param(
                "mating_poisson",
                "Poisson's ratio of shaft or housing. Left out: as the ring.",
                symbol="ν_m",
                required=False,
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("clearance", "Radial clearance of the bearing before fitting.", "um", "G_r"),
            optional("allowable_stress", "Allowable hoop stress, from the bearing maker.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("hoop_stress", "Largest hoop stress in the ring; an outer ring is compressed.", "MPa", "σ_t"),
            Output(
                "race_change", "Growth of the inner race or shrinking of the outer race, on the diameter.", "um", "Δ D"
            ),
            Output("clearance_left", "Radial clearance after fitting.", "um", "G_1"),
            Output("fit_pressure", "Pressure in the fit.", "MPa", "p"),
            Output("race_stress", "Hoop stress at the race, compression negative.", "MPa", "σ_r"),
            Output("interference_used", "Interference on the diameter.", "um", "δ_0"),
            Output("clearance_share", "Share of the interference that is lost as clearance.", "percent", "λ"),
            Output("utilization", "Stress over allowable stress.", "percent", "U"),
        ),
        formulas=(
            "inner: K_r = (D_r² + d²)/(D_r² − d²), K_m = (d² + D_m²)/(d² − D_m²)",
            "inner: p = δ/{d·[(K_r + ν)/E + (K_m − ν_m)/E_m]}, σ_t = p·K_r",
            "outer: K_r = (d² + D_r²)/(d² − D_r²), K_m = (D_m² + d²)/(D_m² − d²)",
            "outer: p = δ/{d·[(K_m + ν_m)/E_m + (K_r − ν)/E]}, σ_t = |σ_r|",
            "|σ_r| = 2·p·d²/|D_r² − d²|, ΔD = |σ_r|·D_r/E",
            "G_1 = G_r − ΔD, λ = ΔD/δ_0",
        ),
        assumptions=(
            "The ring is a plain cylinder; the groove is replaced by the mean diameter.",
            "Shaft and housing are as wide as the ring and stay elastic.",
        ),
        limitations=(
            "Different temperatures of the rings and high speed change the fit; see mechanical/M-2407.",
            "The stress at the bottom of the groove and at lubrication holes is higher.",
        ),
        sources=(LAME,),
        related=("mechanical/M-2401", "mechanical/M-2407", "mechanical/M-3011"),
        formula=_formula,
    )
)
