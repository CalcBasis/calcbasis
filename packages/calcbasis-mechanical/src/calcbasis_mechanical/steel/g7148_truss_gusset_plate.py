"""mechanical/G-7148 — thin gusset plate of a cold-formed truss in compression, AISI S240-20 E4.5."""

from __future__ import annotations

from math import pi, radians, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100, s240

CALC_ID = "mechanical/G-7148"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, fy, free = v["thickness"], v["yield_strength"], v["free_length"]
    spread = v["fastener_gauge"] + 2.0 * v["connection_length"] * tan(radians(30.0))
    width = min(v["plate_width"], spread)
    ratio = width / free
    if not 0.8 * (1 - 1e-6) <= ratio <= 6.0 * (1 + 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: width over free length is {ratio:.2f}, the rule covers 0.8 to 6.0. No result is returned.",
            hint="Move the members closer together, or use a wider plate.",
        )
    rg = 0.47 * ratio + 0.3 if ratio <= 1.5 else 1.0
    critical = 4.0 * pi**2 * E_STEEL / (12.0 * (1.0 - 0.3**2)) * (t / width) ** 2
    slenderness = sqrt(fy / critical)
    rho = 1.0 if slenderness <= 0.673 else (1.0 - 0.22 / slenderness) / slenderness
    nominal = rg * rho * width * t * fy / 1e3
    strength = available(nominal, v["design_basis"], (0.60, 2.50, 0.50))
    out = {
        "available_strength": strength,
        "nominal_strength": nominal,
        "spread_width": spread,
        "width": width,
        "width_ratio": ratio,
        "plate_factor": rg,
        "plate_slenderness": slenderness,
        "effective_width": rho * width,
    }
    if v["axial_force"] is not None:
        out["utilisation"] = v["axial_force"] / strength
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The compression is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thin gusset plate of a cold-formed steel truss in compression (AISI S240)",
        version="1.0.0",
        summary=(
            "Compressive strength of a thin flat gusset plate between truss members, from the width at a spread of 30 degrees, the "
            "free length between the fasteners and the effective width for local buckling."
        ),
        keywords=(
            "thin gusset plate compression cold-formed truss",
            "Whitmore section light gauge gusset",
            "AISI S240 E4.5 gusset plate",
            "gusset plate buckling screws truss heel",
            "冷弯薄壁型钢 桁架 节点板 受压",
            "轻钢屋架 薄节点板 稳定 承载力",
            "节点板 30度 扩散 宽度 AISI S240",
        ),
        inputs=(
            basis_param(),
            Param(
                "thickness",
                "Thickness of the plate without coating.",
                unit="mm",
                symbol="t",
                hard_min=1.438,
                hard_max=2.584,
            ),
            Param(
                "yield_strength", "Yield stress of the plate.", unit="MPa", symbol="F_y", hard_min=227.0, hard_max=345.0
            ),
            Param(
                "plate_width",
                "Width of the plate square to the force at the last row of fasteners.",
                unit="mm",
                symbol="W_p",
                **_POS,
            ),
            Param(
                "fastener_gauge",
                "Distance between the outer lines of fasteners in the member.",
                unit="mm",
                symbol="g",
                **_POS,
            ),
            Param(
                "connection_length",
                "Length from the first to the last row of fasteners.",
                unit="mm",
                symbol="l_c",
                **_POS,
            ),
            Param(
                "free_length",
                "Mean distance between the last rows of fasteners of the members that meet.",
                unit="mm",
                symbol="L_eff",
                **_POS,
            ),
            Param("axial_force", "Compression from the member.", unit="kN", symbol="P", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_strength", "Available compressive strength.", "kN", "P_a"),
            Output("nominal_strength", "Nominal compressive strength.", "kN", "P_n"),
            Output("utilisation", "Compression over available strength.", "1", "P/P_a"),
            Output("spread_width", "Width at a spread of 30° on both sides.", "mm", "W_s", intermediate=True),
            Output("width", "Lesser of plate width and spread width.", "mm", "W_min", intermediate=True),
            Output("width_ratio", "Width over free length.", "1", "W_min/L_eff", intermediate=True),
            Output("plate_factor", "Factor for buckling of the free length.", "1", "R_g", intermediate=True),
            Output("plate_slenderness", "Slenderness for local buckling.", "1", "λ", intermediate=True),
            Output("effective_width", "Effective width.", "mm", "b", intermediate=True),
        ),
        formulas=(
            "P_n = R_g·b·t·F_y",
            "R_g = 0.47·W_min/L_eff + 0.3 (W_min/L_eff ≤ 1.5), 1.0 above",
            "W_min = min(W_p, g + 2·l_c·tan 30°)",
            "b = ρ·W_min, ρ = 1 (λ ≤ 0.673), (1 − 0.22/λ)/λ above",
            "λ = √(F_y/F_cr), F_cr = 4·π²·E/(12·(1 − 0.3²))·(t/W_min)²",
            "P_a = 0.60·P_n (LRFD), 0.50·P_n (LSD), P_n/2.50 (ASD)",
        ),
        assumptions=(
            "The plate is flat, and each member has at least two rows of two fasteners.",
            "The effective width follows AISI S100 appendix 1, 1.1, with k = 4 and the stress F_y.",
        ),
        limitations=(
            "Width over free length between 0.8 and 6.0. Just above 1.5 the factor of the standard steps up from 1.005 to 1.0.",
            "Tension and rupture of the plate and the fasteners need their own checks (mechanical/G-7117, mechanical/G-7129).",
        ),
        sources=(s240("E4.5"), s100("Appendix 1, 1.1")),
        related=("mechanical/G-7117", "mechanical/G-7120", "mechanical/G-7147", "mechanical/G-7129"),
        formula=_formula,
    )
)
