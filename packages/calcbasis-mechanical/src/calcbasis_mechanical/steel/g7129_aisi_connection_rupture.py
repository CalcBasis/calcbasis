"""mechanical/G-7129 — rupture of cold-formed members at connections: shear, tension with shear lag, block shear, J6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7129"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FACTORS = {"weld": (0.60, 2.50, 0.75), "bolt": (0.65, 2.22, 0.75), "screw": (0.50, 3.00, 0.75)}


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this member. No result is returned.",
                hint=f"Enter {name}.",
            )


def shear_lag(v):
    """Table J6.2-1."""
    kind, fastener = v["member"], v["fastener"]
    if kind == "flat_sheet":
        if v["stagger"] is not None or fastener == "weld":
            return 1.0
        _need(v, "sheet_width", "fastener_diameter")
        return min(0.9 + 0.1 * v["fastener_diameter"] * v["holes_in_section"] / v["sheet_width"], 1.0)
    if kind == "all_parts_connected":
        return 1.0
    _need(v, "eccentricity", "connection_length")
    slope = v["eccentricity"] / v["connection_length"]
    if fastener == "weld":
        factor, least = (1.20, 0.4) if kind == "angle" else (0.36, 0.5)
        return max(min(1.0 - factor * slope, 0.9), least)
    _need(v, "free_width", "connected_width")
    free, joined = v["free_width"], v["connected_width"]
    if kind == "angle":
        return 1.0 / (1.1 + 0.5 * free / (joined + free) + 2.0 * slope)
    return 1.0 / (1.1 + free / (joined + 2.0 * free) + slope)


def _formula(v, ctx):
    t, fu, fy, basis = v["thickness"], v["tensile_strength"], v["yield_strength"], v["design_basis"]
    factors = FACTORS[v["fastener"]]
    hole, n = v["hole_diameter"], v["holes_in_section"]
    if v["fastener"] == "weld":
        n = 0.0
    elif hole is None:
        _need(v, "hole_diameter")
    net = v["gross_area"] - n * (hole or 0.0) * t
    if v["stagger"] is not None:
        _need(v, "gauge")
        net += t * v["diagonals"] * v["stagger"] ** 2 / (4.0 * v["gauge"] + 2.0 * (hole or 0.0))
        net = min(net, v["gross_area"])
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holes take away the whole section. No result is returned.",
            hint="Check gross_area, hole_diameter and holes_in_section.",
        )
    lag = shear_lag(v)
    nominal = {"tension_rupture": lag * net * fu}
    if v["shear_gross_area"] is not None and v["fastener"] != "screw":
        _need(v, "shear_net_area", "tension_net_area")
        ubs = 0.5 if v["coped_two_rows"] == "yes" else 1.0
        end = ubs * fu * v["tension_net_area"]
        nominal["block_shear"] = min(0.6 * fy * v["shear_gross_area"], 0.6 * fu * v["shear_net_area"]) + end
    if v["shear_rupture_area"] is not None:
        nominal["shear_rupture"] = 0.6 * fu * v["shear_rupture_area"]
    strengths = {name: available(value, basis, factors) for name, value in nominal.items()}
    gross = v["gross_area"] * fy
    strengths["gross_yielding"] = available(gross, basis, (0.90, 1.67, 0.90))
    strength = min(strengths.values())
    use = v["force"] * 1e3 / strength
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The member is not strong enough here.")
    if v["fastener"] == "screw" and v["shear_gross_area"] is not None:
        ctx.warn("no_block_shear", "AISI S100 does not ask for block shear with screws, so it is left out.")
    out = {name: value / 1e3 for name, value in nominal.items()}
    return out | {
        "gross_yielding": gross / 1e3,
        "available_strength": strength / 1e3,
        "utilisation": use,
        "shear_lag_factor": lag,
        "net_area": net,
    }


def _opt(name, text, unit, symbol, **extra):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Rupture of a cold-formed member at its connection (AISI S100)",
        version="1.0.0",
        summary=(
            "Tension strength of a cold-formed sheet, strap, angle or channel at a bolted, welded or screwed end: yielding, "
            "net section with shear lag, block shear and shear rupture."
        ),
        keywords=(
            "shear lag factor cold-formed angle channel",
            "net section rupture AISI S100 J6.2",
            "block shear cold-formed steel",
            "tension strap net section thin steel",
            "bolted angle one leg Usl",
            "冷弯型钢 剪力滞后系数 AISI S100",
            "冷弯型钢 块状撕裂 净截面",
            "薄壁角钢 单肢连接 受拉",
        ),
        inputs=(
            basis_param(),
            Param("fastener", "Type of connection.", kind="choice", choices=tuple(FACTORS)),
            Param(
                "member",
                "Flat sheet, member with all its parts connected, angle by one leg, or channel by its web.",
                kind="choice",
                choices=("flat_sheet", "all_parts_connected", "angle", "channel"),
            ),
            Param("gross_area", "Gross area in tension.", unit="mm^2", symbol="A_g", **_POS),
            Param("thickness", "Base steel thickness, up to 4.76 mm.", unit="mm", symbol="t", hard_max=4.77, **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "holes_in_section",
                "Number of holes along the failure path.",
                symbol="n_b",
                default=1.0,
                default_reason="One line of fasteners. Not used with welds.",
                whole=True,
                hard_min=1.0,
                hard_max=50.0,
            ),
            _opt("hole_diameter", "Diameter of the holes.", "mm", "d_h"),
            _opt(
                "fastener_diameter", "Diameter of the bolt or screw, for a flat sheet.", "mm", "d", metric_thread=True
            ),
            _opt("sheet_width", "Width of a flat sheet.", "mm", "W"),
            _opt("stagger", "Spacing along the force between two holes of a staggered path.", "mm", "s_1"),
            _opt("gauge", "Spacing across the force between those holes.", "mm", "g"),
            Param(
                "diagonals",
                "Number of sloping parts of the failure path.",
                symbol="n_d",
                default=1.0,
                default_reason="One sloping part. Used only with a stagger.",
                whole=True,
                hard_min=1.0,
                hard_max=50.0,
            ),
            _opt("eccentricity", "Distance from the shear plane to the centroid of the member.", "mm", "x"),
            _opt("connection_length", "Length of the connection along the force.", "mm", "L"),
            _opt("free_width", "Outside width of the leg or flange that is not connected.", "mm", "b_1"),
            _opt("connected_width", "Outside width of the leg or web that is connected.", "mm", "b_2"),
            _opt("shear_gross_area", "Gross area in shear of a block, to check block shear.", "mm^2", "A_gv"),
            _opt("shear_net_area", "Net area in shear of the block.", "mm^2", "A_nv"),
            _opt("tension_net_area", "Net area in tension of the block.", "mm^2", "A_nt"),
            Param(
                "coped_two_rows",
                "Whether the block is in a coped beam end with more than one vertical row.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Even tension on the block.",
            ),
            _opt(
                "shear_rupture_area",
                "Net area for shear rupture: 2·n·t·e_net for tear-out, (h_wc − n_b·d_h)·t for a coped web.",
                "mm^2",
                "A_nr",
            ),
            Param(
                "force",
                "Required force.",
                unit="kN",
                symbol="T",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength.", "kN", "T_a"),
            Output("utilisation", "Force over the available strength.", "1", "U"),
            Output("tension_rupture", "Nominal strength of the net section.", "kN", "P_nt"),
            Output("gross_yielding", "Nominal strength of the gross section.", "kN", "T_n"),
            Output("block_shear", "Nominal block shear strength.", "kN", "P_nr"),
            Output("shear_rupture", "Nominal shear rupture strength.", "kN", "P_nv"),
            Output("shear_lag_factor", "Shear lag factor.", "1", "U_sl", intermediate=True),
            Output("net_area", "Net area.", "mm^2", "A_n", intermediate=True),
        ),
        formulas=(
            "P_nt = U_sl·A_n·F_u, A_n = A_g − n_b·d_h·t + n_d·t·s_1²/(4·g + 2·d_h)",
            "U_sl = 0.9 + 0.1·d·n_b/W (flat sheet), 1.0 with staggered holes",
            "U_sl = 1/[1.1 + 0.5·b_1/(b_2 + b_1) + 2·x/L] (bolted angle)",
            "U_sl = 1/[1.1 + b_1/(b_2 + 2·b_1) + x/L] (bolted channel)",
            "0.4 ≤ U_sl = 1 − 1.20·x/L ≤ 0.9 (welded angle)",
            "0.5 ≤ U_sl = 1 − 0.36·x/L ≤ 0.9 (welded channel)",
            "P_nr = min(0.6·F_y·A_gv, 0.6·F_u·A_nv) + U_bs·F_u·A_nt",
            "P_nv = 0.6·F_u·A_nr, T_n = A_g·F_y",
            "T_a = min(φ·P_n) or min(P_n/Ω)",
        ),
        assumptions=(
            "Welds: φ = 0.60, 0.75 (LSD), Ω = 2.50. Bolts: 0.65, 0.75, 2.22. Screws: 0.50, 0.75, 3.00.",
            "Yielding: φ = 0.90, Ω = 1.67.",
            "Screws use the factors of the bolted shape for angles and channels.",
        ),
        limitations=(
            "Thicker parts than 4.76 mm follow AISC 360 or CSA S16.",
            "For transverse welds only, enter the area of the connected parts as gross_area.",
            "The strength of the bolts, welds and screws is a separate check.",
        ),
        sources=(s100("D2, J6.1 to J6.3, tables J6-1 and J6.2-1"),),
        related=("mechanical/G-7123", "mechanical/G-7120", "mechanical/G-7122", "mechanical/G-7127"),
        formula=_formula,
    )
)
