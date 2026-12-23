"""mechanical/G-7156 — cold-formed beam with holes by the Direct Strength Method, AISI S100-16 F2.1, F3.2.2, F4.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7156"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def distortional(first_yield: float, net: float, critical: float) -> tuple[float, float, float, float]:
    """Strength, slenderness and the two limits of the straight part between the net section and the curve."""

    def curve(slenderness: float) -> float:
        if slenderness <= 0.673:
            return first_yield
        return (1.0 - 0.22 / slenderness) / slenderness * first_yield

    slenderness = sqrt(first_yield / critical)
    first = 0.673 * (net / first_yield) ** 3
    second = 0.673 * (1.7 * (first_yield / net) ** 2.7 - 0.7)
    if slenderness <= first:
        strength = net
    elif slenderness <= second:
        strength = min(net - (net - curve(second)) / (second - first) * (slenderness - first), curve(slenderness))
    else:
        strength = curve(slenderness)
    return strength, slenderness, first, second


def _formula(v, ctx):
    fy = v["yield_strength"]
    if v["net_modulus"] > v["section_modulus"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the net section modulus is above the gross one. No result is returned.",
            hint="The net modulus is that of the section at the hole.",
        )
    my, net = v["section_modulus"] * fy / 1e3, v["net_modulus"] * fy / 1e3
    if v["lateral_buckling_moment"] is None:
        overall = my
        ctx.warn("braced", "No lateral-torsional buckling moment is given: the beam counts as fully braced.")
    else:
        critical = v["lateral_buckling_moment"]
        if critical >= 2.78 * my:
            overall = my
        elif critical > 0.56 * my:
            overall = min(10.0 / 9.0 * my * (1.0 - 10.0 * my / (36.0 * critical)), my)
        else:
            overall = critical
    lam_l = sqrt(overall / v["local_buckling_moment"])
    if lam_l <= 0.776:
        local = overall
    else:
        x = (v["local_buckling_moment"] / overall) ** 0.4
        local = (1.0 - 0.15 * x) * x * overall
    out = {
        "yield_moment": my,
        "net_yield_moment": net,
        "global_strength": overall,
        "local_slenderness": lam_l,
        "local_strength": min(local, net),
    }
    nominal = out["local_strength"]
    if v["distortional_buckling_moment"] is None:
        ctx.warn(
            "no_distortional", "No distortional buckling moment is given: right only without edge-stiffened flanges."
        )
    else:
        strength, lam_d, first, second = distortional(my, net, v["distortional_buckling_moment"])
        out |= {
            "distortional_strength": strength,
            "distortional_slenderness": lam_d,
            "first_limit": first,
            "second_limit": second,
        }
        nominal = min(nominal, strength)
    out["nominal_strength"] = nominal
    out["bending_strength"] = available(nominal, v["design_basis"], (0.90, 1.67, 0.90))
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["bending_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the available strength.")
    return out


def _moment(name, text, symbol, **extra):
    return Param(name, text, unit="kN*m", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel beam with holes by the Direct Strength Method (AISI S100)",
        version="1.0.0",
        summary=(
            "Bending strength of a cold-formed beam with web holes, such as a punched joist, from its elastic buckling moments "
            "with the holes and the net section modulus: lateral-torsional, local and distortional buckling."
        ),
        keywords=(
            "cold-formed beam with holes",
            "punched joist bending strength Direct Strength Method",
            "web hole net section modulus AISI S100 F3.2.2 F4.2",
            "perforated cold-formed steel joist distortional buckling",
            "冷弯型钢 开孔 梁 直接强度法",
            "腹板开孔 檩条 搁栅 受弯 承载力 AISI S100",
            "冲孔 冷弯梁 净截面模量 畸变屈曲",
        ),
        inputs=(
            basis_param(),
            Param(
                "section_modulus", "Gross modulus at the fibre that yields first.", unit="cm^3", symbol="S_f", **_POS
            ),
            Param(
                "net_modulus",
                "Net modulus at the hole, at the fibre that yields first.",
                unit="cm^3",
                symbol="S_fnet",
                **_POS,
            ),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", **_POS),
            _moment("local_buckling_moment", "Elastic local buckling moment, with the holes.", "M_crl"),
            _moment(
                "distortional_buckling_moment",
                "Elastic distortional buckling moment, with the holes, for flanges with edge stiffeners.",
                "M_crd",
                required=False,
            ),
            _moment(
                "lateral_buckling_moment",
                "Elastic lateral-torsional buckling moment, with the holes. Left out: fully braced.",
                "M_cre",
                required=False,
            ),
            Param("moment", "Moment, for the utilisation.", unit="kN*m", symbol="M", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("bending_strength", "Available bending strength.", "kN*m", "M_a"),
            Output("nominal_strength", "Nominal bending strength.", "kN*m", "M_n"),
            Output("utilisation", "Moment over strength.", "1", "η"),
            Output("yield_moment", "Yield moment of the gross section.", "kN*m", "M_y", intermediate=True),
            Output("net_yield_moment", "Yield moment of the net section.", "kN*m", "M_ynet", intermediate=True),
            Output("global_strength", "Strength for lateral-torsional buckling.", "kN*m", "M_ne", intermediate=True),
            Output("local_slenderness", "Local slenderness.", "1", "λ_l", intermediate=True),
            Output("local_strength", "Strength for local buckling.", "kN*m", "M_nl", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness.", "1", "λ_d", intermediate=True),
            Output("first_limit", "Slenderness up to which the net section yields.", "1", "λ_d1", intermediate=True),
            Output("second_limit", "Slenderness from which the usual curve holds.", "1", "λ_d2", intermediate=True),
            Output("distortional_strength", "Strength for distortional buckling.", "kN*m", "M_nd", intermediate=True),
        ),
        formulas=(
            "M_y = S_f·F_y, M_ynet = S_fnet·F_y",
            "M_ne = M_y (M_cre ≥ 2.78·M_y), M_cre (M_cre ≤ 0.56·M_y)",
            "M_ne = (10/9)·M_y·[1 − 10·M_y/(36·M_cre)] between",
            "M_nl = [1 − 0.15·(M_crl/M_ne)^0.4]·(M_crl/M_ne)^0.4·M_ne ≤ M_ynet",
            "λ_l = √(M_ne/M_crl), M_nl = min(M_ne, M_ynet) for λ_l ≤ 0.776",
            "f(λ) = (1 − 0.22/λ)/λ·M_y (λ > 0.673), λ_d = √(M_y/M_crd)",
            "λ_d1 = 0.673·(M_ynet/M_y)³, λ_d2 = 0.673·[1.7·(M_y/M_ynet)^2.7 − 0.7]",
            "M_nd = M_ynet (λ_d ≤ λ_d1), f(λ_d) (λ_d > λ_d2)",
            "M_nd = M_ynet − (M_ynet − f(λ_d2))·(λ_d − λ_d1)/(λ_d2 − λ_d1) ≤ f(λ_d) between",
            "M_n = min(M_nl, M_nd), M_a = 0.90·M_n (LRFD, LSD), M_n/1.67 (ASD)",
        ),
        assumptions=(
            "The buckling moments are elastic ones that count the holes, for example from a finite element or finite strip model.",
            "Without holes the net modulus equals the gross modulus, and the usual curves follow.",
        ),
        limitations=(
            "Shear and web crippling near a hole need their own checks.",
            "The size and the spacing of the holes must lie within the limits of the specification.",
        ),
        sources=(s100("F2.1, F3.2.1, F3.2.2, F4.1, F4.2"),),
        related=("mechanical/G-7106", "mechanical/G-7119", "mechanical/G-7155"),
        formula=_formula,
    )
)
