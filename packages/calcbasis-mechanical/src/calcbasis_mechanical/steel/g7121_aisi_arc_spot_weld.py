"""mechanical/G-7121 — arc spot (puddle) and arc seam welds of thin sheet, AISI S100-16 J2.2 and J2.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100

CALC_ID = "mechanical/G-7121"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WELD = (0.60, 2.55, 0.50)
PAIR = (0.70, 2.20, 0.60)
DECK = (0.60, 2.50, 0.50)
OTHER = (0.50, 3.00, 0.40)


def _refuse(text, hint):
    return CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def spot_sheet_shear(da: float, t: float, fu: float) -> tuple[float, tuple[float, float, float]]:
    """P_nv of Eq. J2.2.2.1-2 to -4 with its factors."""
    root, ratio = math.sqrt(E_STEEL / fu), da / t
    if ratio <= 0.815 * root:
        return 2.20 * t * da * fu, (0.70, 2.20, 0.60)
    if ratio < 1.397 * root:
        return 0.280 * (1.0 + 5.59 * root / ratio) * t * da * fu, (0.55, 2.80, 0.45)
    return 1.40 * t * da * fu, (0.50, 3.05, 0.40)


def _shear(v, de, da):
    """Pairs of nominal strength and factors, for the weld metal and for the sheet."""
    t, fu, fxx = v["thickness"], v["sheet_strength"], v["electrode_strength"]
    if v["joint"] == "sheet_to_sheet":
        if fu > 407.0 or fxx <= fu or not 0.71 <= t <= 1.61:
            raise _refuse(
                "welds between two sheets need F_u up to 407 MPa, F_xx above F_u and t from 0.71 to 1.61 mm.",
                "Use another fastener or tests.",
            )
        return {"sheet": (1.65 * t * da * fu, PAIR)}
    if v["weld"] == "spot":
        return {"metal": (math.pi / 4.0 * de**2 * 0.75 * fxx, WELD), "sheet": spot_sheet_shear(da, t, fu)}
    length = min(v["length"], 3.0 * v["visible_width"])
    return {
        "metal": ((math.pi / 4.0 * de**2 + length * de) * 0.75 * fxx, WELD),
        "sheet": (2.5 * t * fu * (0.25 * length + 0.96 * da), WELD),
    }


def _tension(v, de, da):
    t, fu, fy, fxx = v["thickness"], v["sheet_strength"], v["yield_strength"], v["electrode_strength"]
    if v["weld"] != "spot" or v["joint"] != "to_support":
        raise _refuse(
            "section J2.2.3 gives a tension strength only for spot welds on a support.", "Leave yield_strength out."
        )
    if fxx < 410.0 or fu > 565.0 or fxx <= fu or t * da * fu > 13.3e3:
        raise _refuse(
            "tension needs F_xx of 410 MPa or more and above F_u, F_u up to 565 MPa and t·d_a·F_u up to 13.3 kN.",
            "Leave yield_strength out for shear only.",
        )
    if fy > fu:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: yield_strength is above sheet_strength. No result is returned.",
            hint="Check the two values.",
        )
    nominal = min(math.pi / 4.0 * de**2 * fxx, 0.8 * (fu / fy) ** 2 * t * da * fu)
    return nominal * {"concentric": 1.0, "eccentric": 0.5, "sidelap": 0.7}[v["tension_position"]]


def _formula(v, ctx):
    d, t, basis = v["visible_width"], v["thickness"], v["design_basis"]
    if (v["weld"] == "seam") != (v["length"] is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length belongs to a seam weld and only to it. No result is returned.",
            hint="Enter the length without the round ends.",
        )
    de = 0.7 * d - 1.5 * t
    if v["weld"] == "spot":
        de = min(de, 0.55 * d)
    da = d - t
    if de < 9.53 and v["weld"] == "spot":
        raise _refuse(f"the fused diameter d_e is {de:.1f} mm, below the least of 9.53 mm.", "Use a larger weld.")
    if de <= 0.0:
        raise _refuse("the weld does not reach the lower part.", "Use a wider weld.")
    if t < 0.711 and v["joint"] == "to_support":
        ctx.warn("weld_washer", "The sheet is thinner than 0.711 mm. Weld washers are needed.")
    modes = _shear(v, de, da)
    strengths = {name: available(value, basis, factors) for name, (value, factors) in modes.items()}
    pav = min(strengths.values())
    shear, tension = v["shear_force"] * 1e3, v["tension_force"] * 1e3
    out = {
        "available_shear": pav / 1e3,
        "sheet_shear": modes["sheet"][0] / 1e3,
        "fused_width": de,
        "average_width": da,
        "least_edge_distance": 1.5 * d,
        "shear_utilisation": shear / pav,
    }
    if "metal" in modes:
        out["weld_shear"] = modes["metal"][0] / 1e3
    use = [shear / pav]
    if tension > 0.0 and v["yield_strength"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: yield_strength is needed for tension. No result is returned.",
            hint="Enter the yield strength of the sheet.",
        )
    if v["yield_strength"] is not None:
        pnt = _tension(v, de, da)
        pat = available(pnt, basis, DECK if v["application"] == "deck" else OTHER)
        ratio = tension / pat
        out |= {"nominal_tension": pnt / 1e3, "available_tension": pat / 1e3, "tension_utilisation": ratio}
        use.append(ratio)
        if ratio**1.5 > 0.15 and shear > 0.0:
            if not 11.9 <= d <= 25.9 or v["sheet_strength"] / v["yield_strength"] < 1.02:
                raise _refuse(
                    "shear with tension needs d from 11.9 to 25.9 mm and F_u/F_y of 1.02 or more.", "Use tests."
                )
            out["combined_utilisation"] = (use[0] ** 1.5 + ratio**1.5) ** (1.0 / 1.5)
            use.append(out["combined_utilisation"])
    out["utilisation"] = max(use)
    if max(use) > 1.0 and not math.isclose(max(use), 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The largest utilisation is {max(use):.2f}. The weld is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Arc spot (puddle) and arc seam weld of steel deck (AISI S100)",
        version="1.0.0",
        summary=(
            "Shear and uplift strength of a puddle weld, or shear strength of an arc seam weld, in thin sheet or deck "
            "by AISI S100-16 J2.2 and J2.3."
        ),
        keywords=(
            "arc spot weld strength",
            "puddle weld steel deck",
            "arc seam weld shear strength",
            "deck weld uplift AISI S100",
            "effective diameter de 0.7d 1.5t",
            "电弧点焊 压型钢板 承载力",
            "熔透点焊 楼承板 美标",
            "AISI S100 电弧缝焊",
        ),
        inputs=(
            basis_param(),
            Param("weld", "Round spot weld or seam weld.", kind="choice", choices=("spot", "seam")),
            Param(
                "joint",
                "Sheets on a thicker support, or two equal sheets.",
                kind="choice",
                choices=("to_support", "sheet_to_sheet"),
            ),
            Param(
                "visible_width", "Visible diameter of the spot, or width of the seam.", unit="mm", symbol="d", **_POS
            ),
            Param("length", "Length of a seam without its round ends.", unit="mm", symbol="L", required=False, **_POS),
            Param(
                "thickness",
                "Base steel thickness. On a support, the total of the sheets above it. Between sheets, one sheet.",
                unit="mm",
                symbol="t",
                hard_max=3.81,
                **_POS,
            ),
            Param("sheet_strength", "Tensile strength of the sheet.", unit="MPa", symbol="F_u", hard_max=724.0, **_POS),
            Param(
                "electrode_strength",
                "Tensile strength of the electrode, 414 MPa for E60 and 483 MPa for E70.",
                unit="MPa",
                symbol="F_xx",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength of the sheet. Enter it to get the tension strength.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
            Param(
                "application",
                "Deck or panel, or any other use. It sets the factors in tension.",
                kind="choice",
                choices=("deck", "other"),
                default="other",
                default_reason="Lower strength, on the safe side.",
            ),
            Param(
                "tension_position",
                "Concentric tension, eccentric tension (50 %), or a sidelap of the deck (70 %).",
                kind="choice",
                choices=("concentric", "eccentric", "sidelap"),
                default="concentric",
                default_reason="The usual inner weld of a deck.",
            ),
            Param(
                "shear_force",
                "Required shear per weld.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
            Param(
                "tension_force",
                "Required tension per weld.",
                unit="kN",
                symbol="T",
                default=0.0,
                default_reason="No uplift.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_shear", "Available shear per weld.", "kN", "P_av"),
            Output("available_tension", "Available tension per weld.", "kN", "P_at"),
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("sheet_shear", "Nominal shear of the sheet around the weld.", "kN", "P_nv1"),
            Output("weld_shear", "Nominal shear of the weld metal.", "kN", "P_nv2"),
            Output("nominal_tension", "Nominal tension.", "kN", "P_nt"),
            Output("shear_utilisation", "Shear over the available shear.", "1", "U_v"),
            Output("tension_utilisation", "Tension over the available tension.", "1", "U_t"),
            Output("combined_utilisation", "Shear with tension.", "1", "U_c"),
            Output("least_edge_distance", "Least distance from the weld to an edge.", "mm", "e_min"),
            Output("fused_width", "Effective width of the fused area.", "mm", "d_e", intermediate=True),
            Output("average_width", "Average width of the weld.", "mm", "d_a", intermediate=True),
        ),
        formulas=(
            "d_e = 0.7·d − 1.5·t (≤ 0.55·d for a spot), d_a = d − t",
            "P_nv2 = 0.75·F_xx·π·d_e²/4, φ = 0.60, 0.50, Ω = 2.55",
            "P_nv1 = 2.20·t·d_a·F_u for d_a/t ≤ 0.815·√(E/F_u), φ = 0.70, 0.60, Ω = 2.20",
            "P_nv1 = 0.280·[1 + 5.59·√(E/F_u)/(d_a/t)]·t·d_a·F_u, φ = 0.55, 0.45, Ω = 2.80",
            "P_nv1 = 1.40·t·d_a·F_u for d_a/t ≥ 1.397·√(E/F_u), φ = 0.50, 0.40, Ω = 3.05",
            "P_nv2 = 0.75·F_xx·(π·d_e²/4 + L·d_e) (seam, L ≤ 3·d)",
            "P_nv1 = 2.5·t·F_u·(0.25·L + 0.96·d_a) (seam), φ = 0.60, 0.50, Ω = 2.55",
            "P_nv1 = 1.65·t·d_a·F_u (sheet to sheet), φ = 0.70, 0.60, Ω = 2.20",
            "P_nt = min(F_xx·π·d_e²/4, 0.8·(F_u/F_y)²·t·d_a·F_u)",
            "(V/P_av)^1.5 + (T/P_at)^1.5 ≤ 1 where (T/P_at)^1.5 > 0.15",
            "e_min = 1.5·d",
        ),
        assumptions=(
            "E = 203 000 MPa.",
            "The two φ values are for LRFD and LSD. Tension has φ = 0.60, 0.50 and Ω = 2.50 for deck, else 0.50, 0.40 "
            "and 3.00.",
            "The fused width comes from the visible width. A larger measured width needs a proven welding procedure.",
        ),
        limitations=(
            "The rupture of the sheet at an end or edge (J6) is a separate check.",
            "Top arc seam sidelap welds (J2.4) are not covered.",
        ),
        sources=(s100("J2.2.1 to J2.2.4, J2.3.1, J2.3.2"),),
        related=("mechanical/G-7120", "mechanical/G-7122", "mechanical/G-7123", "mechanical/W-20"),
        formula=_formula,
    )
)
