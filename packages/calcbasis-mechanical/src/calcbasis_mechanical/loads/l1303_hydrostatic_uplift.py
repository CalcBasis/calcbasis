"""mechanical/L-1303 — hydrostatic pressure, buoyancy and uplift stability (GB 50007 5.4.3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._gb_live_sources import en1991_1_1, gb50007

CALC_ID = "mechanical/L-1303"
OWN = Source(
    title="CalcBasis note: hydrostatics",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Hydrostatic pressure p = γw·h; buoyancy N = γw·h·A on a flat base (Archimedes, as GB 50007 5.4.3 "
    "commentary allows for simple cases); lateral force per metre of wall γw·h²/2 acting h/3 above the base.",
)


def _formula(v, ctx):
    gw, h, area, g, kw = v["water_unit_weight"], v["water_head"], v["base_area"], v["weight"], v["k_w"]
    p = gw * h
    n = p * area
    out = {"uplift_pressure": p, "buoyancy": n, "wall_force_per_metre": gw * h**2 / 2.0, "wall_force_lever": h / 3}
    if n > 0.0:
        ratio = g / n
        out["stability_ratio"] = ratio
        out["ballast_needed"] = max(0.0, kw * n - g)
        if ratio < kw:
            ctx.warn("not_stable", f"Gk/Nw,k = {ratio:.3f} < kw = {kw:g}: add ballast or anchors (5.4.3 item 2).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrostatic pressure, buoyancy and uplift check (GB 50007)",
        version="1.0.0",
        summary=(
            "Water pressure on a base below the water table, the buoyancy on its area, the lateral water force "
            "on a wall, and the uplift stability check Gk/Nw,k ≥ kw of GB 50007-2011 5.4.3 (kw = 1.05 in general), "
            "with the extra ballast needed."
        ),
        keywords=(
            "buoyancy",
            "uplift",
            "hydrostatic pressure",
            "anti-floating",
            "抗浮验算",
            "浮力",
            "静水压力",
            "抗浮稳定安全系数",
            "地下室上浮",
        ),  # fmt: skip
        inputs=(
            Param(
                "water_head", "Depth of the base below the design water level.", unit="m", symbol="h_w", hard_min=0.0
            ),  # fmt: skip
            Param("base_area", "Plan area of the base under uplift.", unit="m^2", symbol="A", hard_min=0.0),
            Param(
                "weight",
                "Self weight of the building plus ballast (characteristic).",
                unit="kN",
                symbol="G_k",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "k_w",
                "Uplift safety factor.",
                unit="1",
                symbol="k_w",
                default=1.05,
                default_reason="GB 50007-2011 5.4.3: may be 1.05 in general.",
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "water_unit_weight",
                "Unit weight of water.",
                unit="kN/m^3",
                symbol="γ_w",
                default=10.0,
                default_reason="EN 1991-1-1 Table A.7: water, fresh 10.0 kN/m³.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
        ),
        outputs=(
            Output("stability_ratio", "Weight over buoyancy.", "1", "G_k/N_{w,k}"),
            Output("ballast_needed", "Extra weight to reach kw.", "kN", "ΔG"),
            Output("buoyancy", "Buoyancy on the base.", "kN", "N_{w,k}"),
            Output("uplift_pressure", "Water pressure on the base.", "kN/m^2", "p_w"),
            Output("wall_force_per_metre", "Lateral water force per metre of wall.", "kN/m", "F_w"),
            Output(
                "wall_force_lever", "Height of the lateral force above the base.", "m", "h_w/3", intermediate=True
            ),  # fmt: skip
        ),
        formulas=(
            "p_w = γ_w h_w, N_{w,k} = p_w A, F_w = γ_w h_w²/2",
            "G_k / N_{w,k} ≥ k_w; ΔG = max(0, k_w N_{w,k} − G_k)",
        ),
        assumptions=("Flat base at one level; simple buoyancy case (5.4.3 item 1).",),
        limitations=(
            "GB 55003-2021 (general code for foundations) may set other uplift factors; it was not read.",
            "Anchors or tension piles need their own check (GB 50007 Appendix T).",
        ),
        sources=(
            gb50007(
                "5.4.3 and commentary",
                "Gk/Nw,k ≥ kw, Gk self weight plus ballast, Nw,k buoyancy, kw may be 1.05 in general; for "
                "simple cases buoyancy by Archimedes' principle; otherwise ballast or anti-floating members.",
            ),  # fmt: skip
            en1991_1_1("Annex A, Table A.7", "Water, fresh: 10.0 kN/m³. Read from a public PDF copy."),
            OWN,
        ),
        related=("mechanical/L-1301",),
        formula=_formula,
    )
)
