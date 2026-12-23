"""mechanical/G-7155 — cold-formed column with holes by the Direct Strength Method, AISI S100-16 E2, E3.2.2, E4.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7155"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def distortional(squash: float, net: float, critical: float) -> tuple[float, float, float, float]:
    """Strength, slenderness and the two limits of the straight part between the net section and the curve."""

    def curve(slenderness: float) -> float:
        x = (1.0 / slenderness) ** 1.2
        return (1.0 - 0.25 * x) * x * squash

    slenderness = sqrt(squash / critical)
    first = 0.561 * net / squash
    second = 0.561 * (14.0 * (squash / net) ** 0.4 - 13.0)
    if slenderness <= first:
        strength = net
    elif slenderness <= second:
        strength = net - (net - curve(second)) / (second - first) * (slenderness - first)
    else:
        strength = curve(slenderness) if slenderness > 0.561 else squash
    return strength, slenderness, first, second


def _formula(v, ctx):
    gross, net_area, fy = v["gross_area"], v["net_area"], v["yield_strength"]
    if net_area > gross:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the net area is above the gross area. No result is returned.",
            hint="The net area is the area left at the hole.",
        )
    squash, net = gross * fy / 1e3, net_area * fy / 1e3
    lam = sqrt(squash / v["global_buckling_load"])
    overall = (0.658 ** (lam**2) if lam <= 1.5 else 0.877 / lam**2) * squash
    lam_l = sqrt(overall / v["local_buckling_load"])
    if lam_l <= 0.776:
        local = overall
    else:
        x = (v["local_buckling_load"] / overall) ** 0.4
        local = (1.0 - 0.15 * x) * x * overall
    out = {
        "squash_load": squash,
        "net_squash_load": net,
        "global_slenderness": lam,
        "global_strength": overall,
        "local_slenderness": lam_l,
        "local_strength": min(local, net),
    }
    nominal = out["local_strength"]
    if v["distortional_buckling_load"] is None:
        ctx.warn(
            "no_distortional", "No distortional buckling load is given: right only without edge-stiffened flanges."
        )
    else:
        strength, lam_d, first, second = distortional(squash, net, v["distortional_buckling_load"])
        out |= {
            "distortional_strength": strength,
            "distortional_slenderness": lam_d,
            "first_limit": first,
            "second_limit": second,
        }
        nominal = min(nominal, strength)
    out["nominal_strength"] = nominal
    out["axial_strength"] = available(nominal, v["design_basis"], (0.85, 1.80, 0.80))
    if v["axial_force"] is not None:
        out["utilisation"] = v["axial_force"] / out["axial_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The axial force is above the available strength.")
    return out


def _load(name, text, symbol, **extra):
    return Param(name, text, unit="kN", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel column with holes by the Direct Strength Method (AISI S100)",
        version="1.0.0",
        summary=(
            "Axial strength of a cold-formed column with web holes, such as a punched stud, from its elastic buckling loads "
            "with the holes and the net area: global, local and distortional buckling with yielding at the hole."
        ),
        keywords=(
            "cold-formed column with holes",
            "punched stud axial strength Direct Strength Method",
            "web hole net section AISI S100 E3.2.2 E4.2",
            "perforated cold-formed steel column distortional buckling",
            "冷弯型钢 开孔 柱 直接强度法",
            "腹板开孔 立柱 轴压 承载力 AISI S100",
            "冲孔 龙骨 立柱 净截面 畸变屈曲",
        ),
        inputs=(
            basis_param(),
            Param("gross_area", "Gross area.", unit="mm^2", symbol="A_g", **_POS),
            Param("net_area", "Net area at the hole.", unit="mm^2", symbol="A_net", **_POS),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", **_POS),
            _load("global_buckling_load", "Elastic global buckling load, with the holes.", "P_cre"),
            _load("local_buckling_load", "Elastic local buckling load, with the holes.", "P_crl"),
            _load(
                "distortional_buckling_load",
                "Elastic distortional buckling load, with the holes, for flanges with edge stiffeners.",
                "P_crd",
                required=False,
            ),
            Param(
                "axial_force", "Compression, for the utilisation.", unit="kN", symbol="P", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("axial_strength", "Available axial strength.", "kN", "P_a"),
            Output("nominal_strength", "Nominal axial strength.", "kN", "P_n"),
            Output("utilisation", "Force over strength.", "1", "η"),
            Output("squash_load", "Yield load of the gross section.", "kN", "P_y", intermediate=True),
            Output("net_squash_load", "Yield load of the net section.", "kN", "P_ynet", intermediate=True),
            Output("global_slenderness", "Global slenderness.", "1", "λ_c", intermediate=True),
            Output("global_strength", "Strength for global buckling.", "kN", "P_ne", intermediate=True),
            Output("local_slenderness", "Local slenderness.", "1", "λ_l", intermediate=True),
            Output("local_strength", "Strength for local buckling.", "kN", "P_nl", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness.", "1", "λ_d", intermediate=True),
            Output("first_limit", "Slenderness up to which the net section yields.", "1", "λ_d1", intermediate=True),
            Output("second_limit", "Slenderness from which the usual curve holds.", "1", "λ_d2", intermediate=True),
            Output("distortional_strength", "Strength for distortional buckling.", "kN", "P_nd", intermediate=True),
        ),
        formulas=(
            "P_y = A_g·F_y, P_ynet = A_net·F_y, λ_c = √(P_y/P_cre)",
            "P_ne = 0.658^(λ_c²)·P_y (λ_c ≤ 1.5), 0.877·P_y/λ_c² above",
            "P_nl = [1 − 0.15·(P_crl/P_ne)^0.4]·(P_crl/P_ne)^0.4·P_ne ≤ P_ynet",
            "λ_l = √(P_ne/P_crl), P_nl = min(P_ne, P_ynet) for λ_l ≤ 0.776",
            "f(λ) = [1 − 0.25/λ^1.2]/λ^1.2·P_y, λ_d = √(P_y/P_crd)",
            "λ_d1 = 0.561·P_ynet/P_y, λ_d2 = 0.561·[14·(P_y/P_ynet)^0.4 − 13]",
            "P_nd = P_ynet (λ_d ≤ λ_d1), f(λ_d) (λ_d > λ_d2)",
            "P_nd = P_ynet − (P_ynet − f(λ_d2))·(λ_d − λ_d1)/(λ_d2 − λ_d1) between",
            "P_n = min(P_nl, P_nd)",
            "P_a = 0.85·P_n (LRFD), 0.80·P_n (LSD), P_n/1.80 (ASD)",
        ),
        assumptions=(
            "The buckling loads are elastic ones that count the holes, for example from a finite element or finite strip model.",
            "Without holes the net area equals the gross area, and the usual curves follow.",
        ),
        limitations=(
            "Concentric compression. Bending needs mechanical/G-7156 and an interaction check.",
            "The size and the spacing of the holes must lie within the limits of the specification.",
        ),
        sources=(s100("E2, E3.2.1, E3.2.2, E4.1, E4.2"),),
        related=("mechanical/G-7105", "mechanical/G-7118", "mechanical/G-7156"),
        formula=_formula,
    )
)
