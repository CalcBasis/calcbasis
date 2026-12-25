"""mechanical/G-8413 — fire resistance check of steel members by the load-bearing capacity method of
GB 51249-2017 7.1 or the critical temperature method of 7.2, with the elevated temperature strength and
modulus of 5.1.2 to 5.1.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8413"
CHECKS = (
    "axial_strength",
    "axial_stability",
    "bending_strength",
    "bending_stability",
    "combined_strength",
    "beam_column_stability",
    "frame_beam",
    "frame_column",
)

METHODS = ("load_bearing", "critical_temperature")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_51249 = Source(
    title="GB 51249-2017, Code for fire safety of steel structures in buildings (建筑钢结构防火技术规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.1.2 to 5.1.5, 7.1.1 to 7.1.8 and 7.2.1 to 7.2.7, expressions (5.1.2-1), (5.1.2-2), (5.1.3-1), "
    "(5.1.3-2), (5.1.4), (5.1.5), (7.1.1) to (7.1.8) and (7.2.1) to (7.2.7), table 7.2.1",
    note="Structural steel: f_T = η_sT·f; η_sT = 1.0 (20 °C ≤ T_s ≤ 300 °C), 1.24×10⁻⁸T_s³ − 2.096×10⁻⁵T_s² + "
    "9.228×10⁻³T_s − 0.2168 (300 °C < T_s < 800 °C), 0.5 − T_s/2000 (800 °C ≤ T_s ≤ 1000 °C); E_sT = χ_sT·E_s, "
    "χ_sT = (7T_s − 4780)/(6T_s − 4760) (20 °C ≤ T_s < 600 °C), (1000 − T_s)/(6T_s − 2800) (600 °C ≤ T_s ≤ "
    "1000 °C). Fire-resistant steel: η_sT = 6(T_s − 768)/(5(T_s − 918)) (20 °C ≤ T_s < 700 °C), (1000 − "
    "T_s)/(8(T_s − 600)) (700 °C ≤ T_s ≤ 1000 °C); χ_sT = 1 − (T_s − 20)/2520 (20 °C ≤ T_s < 650 °C), 0.75 − "
    "7(T_s − 650)/2500 (650 °C ≤ T_s < 900 °C), 0.5 − 0.0005T_s (900 °C ≤ T_s ≤ 1000 °C). Members in fire: "
    "N/A_n ≤ f_T (7.1.1); N/(φ_T·A) ≤ f_T, φ_T = α_c·φ (7.1.2), α_c from table 7.1.2 by λ√(f_y/235) and "
    "temperature; M/(φ_bT·W) ≤ f_T, φ_bT = α_b·φ_b (α_b·φ_b ≤ 0.6) or 1.07 − 0.282/(α_b·φ_b) ≤ 1.0 (7.1.4), "
    "α_b from table 7.1.4; N/A_n ± M_x/(γ_x·W_nx) ± M_y/(γ_y·W_ny) ≤ f_T (7.1.5); N/(φ_xT·A) + "
    "β_mx·M_x/(γ_x·W_x(1 − 0.8N/N'_ExT)) + η·β_ty·M_y/(φ_byT·W_y) ≤ f_T and the mirror expression about y "
    "(7.1.6-1, -3), N'_ExT = π²E_sT·A/(1.1λ_x²) (7.1.6-2, -4), η = 0.7 for closed sections and 1.0 otherwise; "
    "frame beams restrained by the slab M ≤ f_T·W_p (7.1.7); frame columns N/(φ_T·A) ≤ 0.7f_T (7.1.8). Critical temperature method (7.2): T_m ≤ T_d, "
    "with the load ratios R = N/(A_n·f) (7.2.1, 7.2.2-1), R' = N/(φ·A·f) (7.2.2-2), R = M/(γ·W_n·f) (7.2.3-1), "
    "R' = M/(φ_b·W·f) (7.2.3-2), R = [N/A_n ± M_x/(γ_x·W_nx) ± M_y/(γ_y·W_ny)]/f (7.2.4, 7.2.5-1), R'_x = "
    "[N/(φ_x·A) + β_mx·M_x/(γ_x·W_x(1 − 0.8N/N'_Ex)) + η·β_ty·M_y/(φ_by·W_y)]/f (7.2.5-2), N'_Ex = "
    "π²E_s·A/(1.1λ_x²) (7.2.5-3) and the mirror R'_y (7.2.5-4, -5), R = M/(W_p·f) (7.2.6), R' = N/(0.7φ·A·f) "
    "(7.2.7); T_d is read from tables 7.2.1, 7.2.2, 7.2.3 and 7.2.5 and is the lowest of the values that apply. "
    "Method cited; text not reproduced. Formula images checked against a public online copy of GB 51249-2017 on "
    "2026-12-21.",
)


def reduction_factors(ts: float, steel: str) -> tuple[float, float]:
    """η_sT and χ_sT of 5.1.2 to 5.1.5."""
    if steel == "structural":
        if ts <= 300.0:
            eta = 1.0
        elif ts < 800.0:
            eta = 1.24e-8 * ts**3 - 2.096e-5 * ts**2 + 9.228e-3 * ts - 0.2168
        else:
            eta = 0.5 - ts / 2000.0
        chi = (7.0 * ts - 4780.0) / (6.0 * ts - 4760.0) if ts < 600.0 else (1000.0 - ts) / (6.0 * ts - 2800.0)
    else:
        eta = 6.0 * (ts - 768.0) / (5.0 * (ts - 918.0)) if ts < 700.0 else (1000.0 - ts) / (8.0 * (ts - 600.0))
        if ts < 650.0:
            chi = 1.0 - (ts - 20.0) / 2520.0
        elif ts < 900.0:
            chi = 0.75 - 7.0 * (ts - 650.0) / 2500.0
        else:
            chi = 0.5 - 0.0005 * ts
    return eta, chi


def strength_critical_temperature(r: float, steel: str) -> float:
    """T'_d with η_sT(T'_d) = R, the inverse of (5.1.2-2) or (5.1.4); table 7.2.1 follows it within 5 °C."""
    if r > reduction_factors(20.0, steel)[0]:
        raise CalcError(
            "out_of_scope",
            f"The load ratio R = {r:.3f} is above η_sT at 20 °C: the member fails its ambient strength check.",
            hint="Check the member at ambient temperature first (GB 50017).",
        )
    lo, hi = 20.0, 1000.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if reduction_factors(mid, steel)[0] >= r:
            lo = mid
        else:
            hi = mid
    return lo


def _need(v, *names):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"The check {v['check']} needs {', '.join(missing)}.",
            hint=f"Enter {', '.join(missing)}.",
        )


def _phi_b(alpha_b: float, phi_b: float) -> float:
    x = alpha_b * phi_b
    return x if x <= 0.6 else min(1.0, 1.07 - 0.282 / x)


def _formula(v, ctx):
    if v["method"] == "critical_temperature":
        return _critical(v, ctx)
    ts = v["steel_temperature"]
    eta, chi = reduction_factors(ts, v["steel_type"])
    if eta <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"At {ts:.0f} °C the code leaves the steel no strength (η_sT = 0), so no member check is possible.",
            hint="The member fails at this temperature; protect it so that the steel stays cooler.",
        )
    f_t = eta * v["design_strength"]
    e_t = chi * v["elastic_modulus"]
    out = {"strength_factor": eta, "modulus_factor": chi, "fire_strength": f_t, "fire_modulus": e_t}
    check = v["check"]
    n = (v["axial_force"] or 0.0) * 1e3
    mx = (v["moment_x"] or 0.0) * 1e6
    my = (v["moment_y"] or 0.0) * 1e6
    if check == "axial_strength":
        _need(v, "axial_force", "net_area")
        stress = n / v["net_area"]
    elif check in ("axial_stability", "frame_column"):
        _need(v, "axial_force", "area", "stability_factor", "buckling_parameter")
        phi_t = v["buckling_parameter"] * v["stability_factor"]
        out["fire_stability_factor"] = phi_t
        stress = n / (phi_t * v["area"])
        if check == "frame_column":
            stress /= 0.7
    elif check == "bending_strength":
        _need(v, "moment_x", "net_modulus_x")
        stress = mx / (v["plastic_factor_x"] * v["net_modulus_x"])
    elif check == "bending_stability":
        _need(v, "moment_x", "modulus_x", "ltb_factor_x", "ltb_parameter")
        phi_bt = _phi_b(v["ltb_parameter"], v["ltb_factor_x"])
        out["fire_ltb_factor"] = phi_bt
        stress = mx / (phi_bt * v["modulus_x"])
    elif check == "combined_strength":
        _need(v, "net_area")
        stress = n / v["net_area"]
        if mx:
            _need(v, "net_modulus_x")
            stress += mx / (v["plastic_factor_x"] * v["net_modulus_x"])
        if my:
            _need(v, "net_modulus_y")
            stress += my / (v["plastic_factor_y"] * v["net_modulus_y"])
    elif check == "frame_beam":
        _need(v, "moment_x", "plastic_modulus")
        stress = mx / v["plastic_modulus"]
    else:
        stress = _beam_column(v, ctx, out, n, mx, my, e_t)
    out["fire_stress"] = stress
    out["utilization"] = stress / f_t
    if out["utilization"] > 1.0:
        ctx.warn("fire_check_fails", f"The check {check} is at {out['utilization']:.2f} of f_T at {ts:.0f} °C.")
    return out


def _strength_ratio(v, n, mx, my):
    """[N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny)]/f (7.2.1, 7.2.3-1, 7.2.4, 7.2.5-1)."""
    s = 0.0
    if n:
        _need(v, "net_area")
        s += n / v["net_area"]
    if mx:
        _need(v, "net_modulus_x")
        s += mx / (v["plastic_factor_x"] * v["net_modulus_x"])
    if my:
        _need(v, "net_modulus_y")
        s += my / (v["plastic_factor_y"] * v["net_modulus_y"])
    return s / v["design_strength"]


def _critical(v, ctx):
    """Critical temperature method, 7.2.1 to 7.2.7."""
    check, f, steel = v["check"], v["design_strength"], v["steel_type"]
    n = (v["axial_force"] or 0.0) * 1e3
    mx = (v["moment_x"] or 0.0) * 1e6
    my = (v["moment_y"] or 0.0) * 1e6
    out = {}
    strength = check in ("axial_strength", "axial_stability", "bending_strength", "bending_stability",
                         "combined_strength", "beam_column_stability", "frame_beam")  # fmt: skip
    temps = []
    if check in ("axial_strength", "axial_stability", "frame_column", "beam_column_stability"):
        _need(v, "axial_force")
    if check in ("bending_strength", "bending_stability", "frame_beam"):
        _need(v, "moment_x")
    if check == "frame_beam":
        _need(v, "plastic_modulus")
        r = mx / (v["plastic_modulus"] * f)
    elif strength:
        if check in ("axial_strength", "axial_stability"):
            _need(v, "net_area")
            r = _strength_ratio(v, n, 0.0, 0.0)
        elif check in ("bending_strength", "bending_stability"):
            _need(v, "net_modulus_x")
            r = _strength_ratio(v, 0.0, mx, 0.0)
        else:
            r = _strength_ratio(v, n, mx, my)
    if strength:
        out["load_ratio"] = r
        if not 0.30 <= r <= 0.90:
            ctx.warn("load_ratio_outside_table", f"R = {r:.3f} is outside the range 0.30 to 0.90 of table 7.2.1.")
        t1 = strength_critical_temperature(r, steel)
        out["strength_critical_temperature"] = t1
        temps.append(t1)
    if check in ("axial_stability", "frame_column"):
        _need(v, "area", "stability_factor", "stability_critical_temperature")
        r1 = n / (v["stability_factor"] * v["area"] * f)
        out["stability_load_ratio"] = r1 / 0.7 if check == "frame_column" else r1
        temps.append(v["stability_critical_temperature"])
    elif check == "bending_stability":
        _need(v, "modulus_x", "ltb_factor_x", "stability_critical_temperature")
        out["stability_load_ratio"] = mx / (_phi_b(1.0, v["ltb_factor_x"]) * v["modulus_x"] * f)
        temps.append(v["stability_critical_temperature"])
    elif check == "beam_column_stability":
        _need(v, "area", "modulus_x", "slenderness_x", "slenderness_y", "stability_factor", "stability_factor_y",
              "stability_critical_temperature", "stability_critical_temperature_y")  # fmt: skip
        a = v["area"]
        eta = 0.7 if v["closed_section"] == "yes" else 1.0
        ne_x = math.pi**2 * v["elastic_modulus"] * a / (1.1 * v["slenderness_x"] ** 2)
        ne_y = math.pi**2 * v["elastic_modulus"] * a / (1.1 * v["slenderness_y"] ** 2)
        out["euler_parameter_x"] = ne_x / 1e3
        out["euler_parameter_y"] = ne_y / 1e3
        for ne, axis in ((ne_x, "x"), (ne_y, "y")):
            if 0.8 * n >= ne:
                raise CalcError(
                    "out_of_scope",
                    f"0.8N ≥ N'_E{axis}: the amplification term of (7.2.5) has no meaning.",
                    hint="The member buckles at ambient temperature; reduce the load or the slenderness.",
                )
        phi_bx = phi_by = 1.0
        if mx:
            _need(v, "ltb_factor_x")
            phi_bx = _phi_b(1.0, v["ltb_factor_x"])
        if my:
            _need(v, "modulus_y", "ltb_factor_y")
            phi_by = _phi_b(1.0, v["ltb_factor_y"])
        wy = v["modulus_y"] or 1.0
        rx = (n / (v["stability_factor"] * a) + v["beta_mx"] * mx / (v["plastic_factor_x"] * v["modulus_x"]
              * (1 - 0.8 * n / ne_x)) + eta * v["beta_ty"] * my / (phi_by * wy)) / f  # fmt: skip
        ry = (n / (v["stability_factor_y"] * a) + eta * v["beta_tx"] * mx / (phi_bx * v["modulus_x"])
              + v["beta_my"] * my / (v["plastic_factor_y"] * wy * (1 - 0.8 * n / ne_y))) / f  # fmt: skip
        out["stability_load_ratio"] = rx
        out["stability_load_ratio_y"] = ry
        temps += [v["stability_critical_temperature"], v["stability_critical_temperature_y"]]
    td = min(temps)
    out["critical_temperature"] = td
    if v["steel_temperature"] > td:
        ctx.warn(
            "fire_check_fails",
            f"The steel temperature {v['steel_temperature']:.0f} °C is above the critical temperature {td:.0f} °C.",
        )
    return out


def _beam_column(v, ctx, out, n, mx, my, e_t):
    """(7.1.6-1) to (7.1.6-4)."""
    _need(v, "axial_force", "area", "modulus_x", "slenderness_x", "slenderness_y", "stability_factor",
          "stability_factor_y", "buckling_parameter", "buckling_parameter_y")  # fmt: skip
    a = v["area"]
    eta = 0.7 if v["closed_section"] == "yes" else 1.0
    phi_xt = v["buckling_parameter"] * v["stability_factor"]
    phi_yt = v["buckling_parameter_y"] * v["stability_factor_y"]
    ne_x = math.pi**2 * e_t * a / (1.1 * v["slenderness_x"] ** 2)
    ne_y = math.pi**2 * e_t * a / (1.1 * v["slenderness_y"] ** 2)
    out.update(fire_stability_factor=phi_xt, fire_stability_factor_y=phi_yt)
    out["euler_parameter_x"] = ne_x / 1e3
    out["euler_parameter_y"] = ne_y / 1e3
    for ne, axis in ((ne_x, "x"), (ne_y, "y")):
        if 0.8 * n >= ne:
            raise CalcError(
                "out_of_scope",
                f"0.8N ≥ N'_E{axis}T: the amplification term of (7.1.6) has no meaning.",
                hint="The member buckles at this temperature; reduce the load or the slenderness.",
            )
    phi_bxt = phi_byt = 1.0
    if mx:
        _need(v, "ltb_factor_x", "ltb_parameter")
        phi_bxt = _phi_b(v["ltb_parameter"], v["ltb_factor_x"])
        out["fire_ltb_factor"] = phi_bxt
    if my:
        _need(v, "modulus_y", "ltb_factor_y", "ltb_parameter")
        phi_byt = _phi_b(v["ltb_parameter"], v["ltb_factor_y"])
        out["fire_ltb_factor_y"] = phi_byt
    wy = v["modulus_y"] or 1.0
    sx = (n / (phi_xt * a) + v["beta_mx"] * mx / (v["plastic_factor_x"] * v["modulus_x"] * (1 - 0.8 * n / ne_x))
          + eta * v["beta_ty"] * my / (phi_byt * wy))  # fmt: skip
    sy = (n / (phi_yt * a) + eta * v["beta_tx"] * mx / (phi_bxt * v["modulus_x"])
          + v["beta_my"] * my / (v["plastic_factor_y"] * wy * (1 - 0.8 * n / ne_y)))  # fmt: skip
    out["stress_in_plane_x"] = sx
    out["stress_in_plane_y"] = sy
    return max(sx, sy)


register(
    Calculation(
        id=CALC_ID,
        name="Fire resistance of steel members by the load-bearing capacity method (GB 51249)",
        version="1.1.1",
        summary=(
            "Checks a steel member at a given steel temperature by GB 51249-2017 7.1: the strength f_T = η_sT·f "
            "and modulus E_sT = χ_sT·E_s of structural or fire-resistant steel (5.1.2 to 5.1.5), then the axial "
            "strength and stability, bending strength and stability, combined strength, beam-column stability "
            "about both axes, frame beams restrained by the slab, and frame columns. The stability parameters α_c "
            "and α_b of tables 7.1.2 and 7.1.4 and the ambient stability factors φ and φ_b are entered by the user. "
            "The critical temperature method of 7.2 gives the load ratios R and R', the strength critical "
            "temperature from R by inverting η_sT, and compares the steel temperature with the lowest critical "
            "temperature; stability critical temperatures from tables 7.2.2, 7.2.3 and 7.2.5 are entered."
        ),
        keywords=(
            "steel member fire resistance check GB 51249",
            "load-bearing capacity method fire steel",
            "钢构件耐火验算 承载力法",
            "高温下钢材强度设计值 折减系数",
            "火灾下 压弯构件 稳定 国标",
            "耐火钢 高温 屈服强度折减",
            "临界温度法 荷载比 钢构件",
            "critical temperature load ratio steel GB 51249",
        ),
        inputs=(
            Param("check", "Which member check of 7.1 (or the matching clause of 7.2).", kind="choice", choices=CHECKS),
            Param(
                "method",
                "Load-bearing capacity method (7.1) or critical temperature method (7.2).",
                kind="choice",
                choices=METHODS,
                default="load_bearing",
                default_reason="the method of version 1.0.0",
            ),
            Param(
                "steel_temperature",
                "Steel temperature T_s (T_m in 7.2) at the design fire resistance time.",
                unit="degC",
                symbol="T_s",
                hard_min=20.0,
                hard_max=1000.0,
            ),
            Param(
                "steel_type",
                "Structural steel (5.1.2, 5.1.3) or fire-resistant steel (5.1.4, 5.1.5).",
                kind="choice",
                choices=("structural", "fire_resistant"),
                default="structural",
                default_reason="Q235 to Q420 structural steel, the usual case",
            ),
            Param(
                "design_strength", "Ambient design strength f of the steel (GB 50017).", unit="MPa", symbol="f", **_POS
            ),  # fmt: skip
            Param(
                "elastic_modulus",
                "Ambient elastic modulus E_s.",
                unit="MPa",
                symbol="E_s",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
            Param(
                "axial_force",
                "Design axial force N in fire (magnitude).",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "moment_x",
                "Design moment M_x about the strong axis in fire.",
                unit="kN*m",
                symbol="M_x",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "moment_y",
                "Design moment M_y about the weak axis in fire.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param("net_area", "Net area A_n.", unit="mm**2", symbol="A_n", required=False, **_POS),
            Param("area", "Gross area A.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "net_modulus_x", "Net section modulus W_nx.", unit="mm**3", symbol="W_nx", required=False, **_POS
            ),  # fmt: skip
            Param(
                "net_modulus_y", "Net section modulus W_ny.", unit="mm**3", symbol="W_ny", required=False, **_POS
            ),  # fmt: skip
            Param(
                "modulus_x",
                "Gross section modulus W_x for the compression fibre.",
                unit="mm**3",
                symbol="W_x",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "modulus_y",
                "Gross section modulus W_y for the compression fibre.",
                unit="mm**3",
                symbol="W_y",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "plastic_modulus",
                "Plastic section modulus W_p of a frame beam (7.1.7).",
                unit="mm**3",
                symbol="W_p",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "plastic_factor_x",
                "Section plastic development factor γ_x (GB 50017).",
                symbol="γ_x",
                default=1.0,
                default_reason="no plastic development, the conservative value",
                **_POS,
            ),
            Param(
                "plastic_factor_y",
                "Section plastic development factor γ_y (GB 50017).",
                symbol="γ_y",
                default=1.0,
                default_reason="no plastic development, the conservative value",
                **_POS,
            ),
            Param(
                "stability_factor",
                "Ambient axial stability factor φ (φ_x for 7.1.6), GB 50017.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),  # fmt: skip
            Param(
                "stability_factor_y",
                "Ambient axial stability factor φ_y for 7.1.6.",
                symbol="φ_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),  # fmt: skip
            Param(
                "buckling_parameter",
                "α_c of table 7.1.2 for φ (by λ√(f_y/235) and temperature; 1.0 up to 50 °C).",
                symbol="α_c",
                required=False,
                **_POS,
            ),
            Param(
                "buckling_parameter_y", "α_c of table 7.1.2 for φ_y (7.1.6).", symbol="α_cy", required=False, **_POS
            ),  # fmt: skip
            Param(
                "ltb_factor_x",
                "Ambient beam stability factor φ_b (φ_bx), GB 50017, not modified above 0.6.",
                symbol="φ_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),  # fmt: skip
            Param(
                "ltb_factor_y",
                "Ambient beam stability factor φ_by for weak-axis bending (7.1.6).",
                symbol="φ_by",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),  # fmt: skip
            Param("ltb_parameter", "α_b of table 7.1.4 (by temperature).", symbol="α_b", required=False, **_POS),
            Param("slenderness_x", "Slenderness λ_x (7.1.6).", symbol="λ_x", required=False, **_POS),
            Param("slenderness_y", "Slenderness λ_y (7.1.6).", symbol="λ_y", required=False, **_POS),
            Param(
                "beta_mx",
                "Equivalent moment factor β_mx in the plane of M_x.",
                symbol="β_mx",
                default=1.0,
                default_reason="the value with transverse load and no end moments",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "beta_my",
                "Equivalent moment factor β_my in the plane of M_y.",
                symbol="β_my",
                default=1.0,
                default_reason="the value with transverse load and no end moments",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "beta_tx",
                "Equivalent moment factor β_tx out of the plane of M_x.",
                symbol="β_tx",
                default=1.0,
                default_reason="the value with transverse load and no end moments",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "beta_ty",
                "Equivalent moment factor β_ty out of the plane of M_y.",
                symbol="β_ty",
                default=1.0,
                default_reason="the value with transverse load and no end moments",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "stability_critical_temperature",
                "Stability critical temperature T''_d (T''_dx) from table 7.2.2, 7.2.3 or 7.2.5 (method 7.2).",
                unit="degC",
                symbol="T''_d",
                required=False,
                hard_min=20.0,
                hard_max=1000.0,
            ),
            Param(
                "stability_critical_temperature_y",
                "Stability critical temperature T''_dy from table 7.2.5 (method 7.2, beam-columns).",
                unit="degC",
                symbol="T''_dy",
                required=False,
                hard_min=20.0,
                hard_max=1000.0,
            ),
            Param(
                "closed_section",
                "Closed section (η = 0.7) or other (η = 1.0) in (7.1.6).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="η = 1.0, the larger value",
            ),
        ),
        outputs=(
            Output("utilization", "Stress of the check divided by f_T (0.7f_T for frame columns), method 7.1.", "1"),
            Output(
                "critical_temperature", "Critical temperature T_d, the lowest that applies (method 7.2).", "degC", "T_d"
            ),
            Output("strength_critical_temperature", "T'_d with η_sT(T'_d) = R (table 7.2.1).", "degC", "T'_d"),
            Output("load_ratio", "Strength load ratio R (7.2.1, 7.2.3-1, 7.2.4, 7.2.5-1, 7.2.6).", "1", "R"),
            Output(
                "stability_load_ratio",
                "Stability load ratio R' (R'_x), (7.2.2-2), (7.2.3-2), (7.2.5-2), (7.2.7).",
                "1",
                "R'",
            ),
            Output("stability_load_ratio_y", "Stability load ratio R'_y (7.2.5-4).", "1", "R'_y"),
            Output("fire_strength", "f_T = η_sT·f (5.1.2-1).", "MPa", "f_T"),
            Output("fire_modulus", "E_sT = χ_sT·E_s (5.1.3-1).", "MPa", "E_sT"),
            Output("strength_factor", "η_sT (5.1.2-2) or (5.1.4).", "1", "η_sT"),
            Output("modulus_factor", "χ_sT (5.1.3-2) or (5.1.5).", "1", "χ_sT"),
            Output("fire_stress", "Left side of the check, divided by 0.7 for frame columns.", "MPa", "σ_fi"),
            Output("fire_stability_factor", "φ_T = α_c·φ (φ_xT in 7.1.6).", "1", "φ_T"),
            Output("fire_stability_factor_y", "φ_yT = α_cy·φ_y.", "1", "φ_yT"),
            Output("fire_ltb_factor", "φ_bT (φ_bxT in 7.1.6), (7.1.4-2).", "1", "φ_bT"),
            Output("fire_ltb_factor_y", "φ_byT, (7.1.4-2).", "1", "φ_byT"),
            Output("euler_parameter_x", "N'_ExT = π²E_sT·A/(1.1λ_x²) (7.1.6-2); with E_s in 7.2.5-3.", "kN", "N'_ExT"),
            Output("euler_parameter_y", "N'_EyT = π²E_sT·A/(1.1λ_y²) (7.1.6-4); with E_s in 7.2.5-5.", "kN", "N'_EyT"),
            Output("stress_in_plane_x", "Left side of (7.1.6-1).", "MPa", intermediate=True),
            Output("stress_in_plane_y", "Left side of (7.1.6-3).", "MPa", intermediate=True),
        ),
        formulas=(
            "f_T = η_sT·f,   E_sT = χ_sT·E_s",
            "η_sT = 1.0 (T_s ≤ 300 °C),   0.5 − T_s/2000 (800 °C ≤ T_s ≤ 1000 °C)",
            "300–800 °C: η_sT = 1.24×10⁻⁸T_s³ − 2.096×10⁻⁵T_s²",
            "   + 9.228×10⁻³T_s − 0.2168   (300–800 °C)",
            "χ_sT = (7T_s − 4780)/(6T_s − 4760) (< 600 °C),   (1000 − T_s)/(6T_s − 2800)",
            "fire-resistant: η_sT = 6(T_s − 768)/(5(T_s − 918)),   (1000 − T_s)/(8(T_s − 600)) (≥ 700 °C)",
            "fire-resistant: χ_sT = 1 − (T_s − 20)/2520,   0.75 − 7(T_s − 650)/2500,   0.5 − 0.0005T_s",
            "N/A_n ≤ f_T;   N/(φ_T·A) ≤ f_T,   φ_T = α_c·φ",
            "M/(γ·W_n) ≤ f_T;   M/(φ_bT·W) ≤ f_T",
            "φ_bT = α_b·φ_b (≤ 0.6),   1.07 − 0.282/(α_b·φ_b) ≤ 1.0",
            "N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny) ≤ f_T",
            "N/(φ_xT·A) + β_mx·M_x/(γ_x·W_x(1 − 0.8N/N'_ExT)) + η·β_ty·M_y/(φ_byT·W_y) ≤ f_T",
            "N/(φ_yT·A) + η·β_tx·M_x/(φ_bxT·W_x) + β_my·M_y/(γ_y·W_y(1 − 0.8N/N'_EyT)) ≤ f_T",
            "N'_ExT = π²E_sT·A/(1.1λ_x²),   N'_EyT = π²E_sT·A/(1.1λ_y²)",
            "frame beam: M ≤ f_T·W_p;   frame column: N/(φ_T·A) ≤ 0.7f_T",
            "7.2: T_m ≤ T_d = min(T'_d, T''_d),   η_sT(T'_d) = R",
            "R = N/(A_n·f),   R = M/(γ·W_n·f),   R = M/(W_p·f)",
            "R' = N/(φ·A·f),   R' = M/(φ_b·W·f),   R' = N/(0.7φ·A·f)",
            "R = [N/A_n + M_x/(γ_x·W_nx) + M_y/(γ_y·W_ny)]/f",
            "R'_x = [N/(φ_x·A) + β_mx·M_x/(γ_x·W_x(1 − 0.8N/N'_Ex))",
            "   + η·β_ty·M_y/(φ_by·W_y)]/f,   N'_Ex = π²E_s·A/(1.1λ_x²)",
        ),
        assumptions=(
            "The bending strength check (7.1.3) is missing from the copy read; it is taken as M/(γ·W_n) ≤ f_T, the "
            "form of (7.1.5) with N = M_y = 0 and of the load ratio (7.2.3-1).",
            "α_c (table 7.1.2) and α_b (table 7.1.4) are entered by the user from the tables; the ambient "
            "stability factors φ and φ_b come from GB 50017 and are also entered.",
            "Forces and moments are entered as magnitudes and their stresses added, the ± of (7.1.5) taken as the "
            "most unfavourable sign.",
            "In (7.1.6) φ_bxT and φ_byT are taken as 1.0 when the matching moment is zero.",
            "The steel temperature is uniform over the section (6.2 applies to light members with F/V above 10).",
            "Method 7.2: T'_d is found by inverting η_sT of (5.1.2-2) or (5.1.4) at η_sT = R; table 7.2.1 was "
            "derived the same way (commentary 7.2.1 to 7.2.7) and its printed values are up to 2 °C (structural) "
            "and 5 °C (fire-resistant, R = 0.90) below the inverse, so a reader of the table may get a slightly lower "
            "T_d. Outside R = 0.30 to 0.90 the inverse goes beyond the table.",
            "Method 7.2: the stability critical temperatures of tables 7.2.2, 7.2.3 and 7.2.5 are whole tables and "
            "are entered by the user; R'_y (7.2.5-4) is the mirror of R'_x with φ_y, φ_bx, β_tx, β_my and γ_y.",
            "Method 7.2: φ_b above 0.6 is replaced by 1.07 − 0.282/φ_b ≤ 1.0 as GB 50017 does for its φ_b.",
        ),
        limitations=(
            "The steel temperature is an input; heating of the member (6.2) and the protection thickness (7.2.8) "
            "are in G-8414.",
            "Steel and concrete composite members (chapter 8) are not covered.",
        ),
        sources=(GB_51249,),
        related=(
            "mechanical/G-8414",
            "mechanical/G-8405",
            "mechanical/G-8408",
            "mechanical/G-8412",
            "mechanical/G-2302",
        ),
        formula=_formula,
    )
)
