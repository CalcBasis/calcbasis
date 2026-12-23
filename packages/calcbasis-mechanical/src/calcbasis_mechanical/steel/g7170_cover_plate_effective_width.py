"""mechanical/G-7170 — compression cover plate held by spaced connectors on fluted deck, AISI S100-16 appendix 1, 1.1.4."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100

CALC_ID = "mechanical/G-7170"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _winter(lam):
    return 1.0 if lam <= 0.673 else (1.0 - 0.22 / lam) / lam


def _formula(v, ctx):
    w, t, s, f, fy = (v[k] for k in ("line_spacing", "thickness", "connector_spacing", "stress", "yield_strength"))
    if not 100.0 <= w / t <= 350.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: w/t = {w / t:.0f}, but the tests cover 100 to 350. No result is returned.",
            hint="For closer connection lines use mechanical/G-7117 with connectors spaced after AISI S100 I1.3.",
        )
    if f > fy * (1 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: stress is above yield_strength. No result is returned.",
            hint="stress is that of the cover plate when the extreme fibre reaches the yield strength.",
        )
    column = 3.29 * E_STEEL / (s / t) ** 2
    plate = 4.0 * pi**2 * E_STEEL / (12.0 * (1.0 - 0.3**2)) * (t / w) ** 2
    out = {"column_buckling_stress": column, "plate_buckling_stress": plate}
    buckled = f >= column
    if buckled:
        rho_t = _winter(sqrt(column / plate))
        rho_m = min(1.0, 8.0 * fy / f * sqrt(t * column / (v["depth"] * f)))
        rho = rho_t * rho_m
        out |= {"local_factor": rho_t, "post_buckling_factor": rho_m}
        ctx.warn("buckled_between_connectors", "The plate buckles between the connectors along the span.")
    else:
        rho = _winter(sqrt(f / plate))
    out |= {"reduction_factor": rho, "effective_width": rho * w, "full_spacing": t * sqrt(3.29 * E_STEEL / f)}
    if v["edge_width"] is not None:
        e = v["edge_width"]
        out["stiffener_width"] = 2.0 * e + min(0.75 * s, w) if buckled else e
        out["stiffener_stress"] = max(rho_m * f, column) if buckled else f
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression cover plate on fluted deck with spaced connectors: effective width (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of the flat plate of cellular deck in compression between two lines of connectors, with buckling "
            "between the connectors along the span, and the values for its edge stiffener."
        ),
        keywords=(
            "cellular deck compression plate effective width",
            "cover plate intermittent connections buckling",
            "connector spacing built-up deck compression",
            "AISI S100 1.1.4 intermittent connections",
            "盖板 间断连接 有效宽度 冷弯",
            "压型钢板 平板 受压 连接间距 屈曲",
            "组合 盖板 螺钉 焊点 间距 AISI S100",
        ),
        inputs=(
            Param(
                "line_spacing",
                "Distance between two lines of connectors across the plate.",
                unit="mm",
                symbol="w",
                **_POS,
            ),
            Param(
                "connector_spacing",
                "Spacing of the connectors along the span.",
                unit="mm",
                symbol="s",
                hard_min=50.8,
                hard_max=203.2,
            ),
            Param("thickness", "Thickness of the cover plate.", unit="mm", symbol="t", hard_min=0.88, hard_max=1.53),
            Param("depth", "Whole depth of the built-up deck.", unit="mm", symbol="d", hard_min=38.0, hard_max=191.0),
            Param("stress", "Compression in the cover plate.", unit="MPa", symbol="f", **_POS),
            Param(
                "yield_strength",
                "Yield strength of the cover plate.",
                unit="MPa",
                symbol="F_y",
                hard_min=227.0,
                hard_max=414.0,
            ),
            Param(
                "edge_width",
                "Flat width from the last line of connectors to the edge stiffener, for the stiffener values.",
                unit="mm",
                symbol="e",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width between two lines of connectors.", "mm", "b"),
            Output("reduction_factor", "Effective over full width.", "1", "ρ"),
            Output("column_buckling_stress", "Buckling stress between connectors along the span.", "MPa", "F_c"),
            Output("full_spacing", "Connector spacing without buckling along the span.", "mm", "s_0"),
            Output("stiffener_width", "Flat width to use for the edge stiffener.", "mm", "w_e"),
            Output("stiffener_stress", "Stress to use for the edge stiffener.", "MPa", "f_e"),
            Output("plate_buckling_stress", "Buckling stress between the lines.", "MPa", "F_crl", intermediate=True),
            Output("local_factor", "Factor for buckling between the lines.", "1", "ρ_t", intermediate=True),
            Output("post_buckling_factor", "Factor for buckling along the span.", "1", "ρ_m", intermediate=True),
        ),
        formulas=(
            "b = ρ·w, F_c = 3.29·E/(s/t)², s_0 = t·√(3.29·E/f)",
            "F_crl = 4·π²·E/(12·(1 − μ²))·(t/w)²",
            "f < F_c: ρ = (1 − 0.22/λ)/λ, λ = √(f/F_crl)",
            "f ≥ F_c: ρ = ρ_t·ρ_m, ρ_t = (1 − 0.22/λ_t)/λ_t, λ_t = √(F_c/F_crl)",
            "ρ_m = 8·(F_y/f)·√(t·F_c/(d·f)) ≤ 1",
            "ρ and ρ_t are 1 for λ up to 0.673",
            "f ≥ F_c: w_e = 2·e + min(0.75·s, w), f_e = max(ρ_m·f, F_c)",
        ),
        assumptions=(
            "E = 203 000 MPa, μ = 0.3. Deck with several flutes in bending, cover plate with edge stiffeners.",
            "For deflection, use the service stress for f and the largest service stress for F_y.",
        ),
        limitations=(
            "Not for members with one flute, nor for columns.",
            "The edge stiffener itself follows from mechanical/G-7117 with w_e and f_e.",
        ),
        sources=(s100("appendix 1, 1.1, 1.1.4 and commentary"),),
        related=("mechanical/G-7117", "mechanical/G-7130", "mechanical/G-7164"),
        formula=_formula,
    )
)
