"""Fastener pattern, profile and warping of fluted steel deck, after AISI S310-20."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

from ._aisi_s100 import E_STEEL

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SUPPORT_FACTOR = {1: 1.00, 2: 1.00, 3: 0.90, 4: 0.80, 5: 0.71, 6: 0.64}


SUPPORT = {"weld": 1.15, "screw": 1.3, "wood_screw_or_nail": 1.5}
SIDELAP = {"weld": 1.25, "screw": 3.0, "button_punch": 30.0}


def s310(section: str) -> Source:
    return Source(
        title="AISI S310-20 with Supplement 1 (2022), North American Standard for the Design of Profiled Steel "
        "Diaphragm Panels",
        publisher="American Iron and Steel Institute",
        url="https://www.buildusingsteel.org/aisi-design-standards-s100-s200-s300-s400-series/",
        license_status="method_cited",
        section=section,
        note="Read on 2026-12-23 from the copy that the institute publishes. Text not reproduced.",
    )


def mm(name: str, text: str, symbol: str, **extra) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, **{**_POS, **extra})


def panel_params() -> tuple[Param, ...]:
    position = Param("position", "Distance from one side of the panel, 0 to the cover width.", unit="mm", hard_min=0.0)
    return (
        mm("panel_length", "Total length of the panel.", "L"),
        Param(
            "spans",
            "Number of equal spans that one panel covers.",
            symbol="n_sp",
            whole=True,
            hard_min=1.0,
            hard_max=40.0,
        ),
        mm("cover_width", "Cover width of one panel.", "w"),
        mm(
            "thickness",
            "Base steel thickness of the deck.",
            "t",
            hard_min=0.35,
            hard_max=1.91,
            hard_min_exclusive=False,
        ),
        mm("depth", "Depth of the profile.", "D_d", hard_min=12.0, hard_max=191.0, hard_min_exclusive=False),
        mm("pitch", "Distance between flutes.", "d", hard_max=305.0),
        mm("bottom_flat", "Whole width of the bottom flat, between the points of intercept.", "b_f"),
        mm("top_flat", "Width of the top flat, between the points of intercept.", "f"),
        mm("web_flat", "Sloping width of one web, between the points of intercept.", "w_w"),
        Param(
            "end_fasteners",
            "Fasteners that hold one panel at its end, one row each, from side lap to side lap. List a place twice if two "
            "fasteners share one flute.",
            kind="table",
            min_rows=2,
            max_rows=60,
            fields=(position,),
        ),
        Param(
            "interior_fasteners",
            "The same at each interior support. The end pattern if left out.",
            kind="table",
            min_rows=2,
            max_rows=60,
            fields=(position,),
            required=False,
        ),
        Param(
            "sidelap_connections",
            "Number of side lap connections along the panel length, without those into supports.",
            symbol="n_s",
            whole=True,
            hard_min=0.0,
            hard_max=1000.0,
        ),
    )


def positions(rows, width: float, calc_id: str, name: str) -> list[float]:
    """Sorted distances from the panel centre line. Both side laps must be held."""
    x = sorted(row["position"] - width / 2.0 for row in rows)
    if x[-1] > width / 2.0 * 1.001 or x[0] > -width / 2.0 * 0.98 or x[-1] < width / 2.0 * 0.98:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {name} must run from one side lap (0) to the other (the cover width). No result is returned.",
            hint="Give positions such as 0, 305, 610 and 914 mm for a cover width of 914 mm.",
        )
    if max(b - a for a, b in zip(x, x[1:], strict=False)) > 460.0 * 1.005:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: {name} has a gap above 460 mm. No result is returned.",
            hint="AISI S310 asks for support fasteners at most 460 mm apart.",
        )
    return x


def group_factor(x: list[float], width: float) -> float:
    """α²: sum of the squares over the squared width."""
    return sum(v * v for v in x) / width**2


def distribution(x: list[float], width: float) -> float:
    """α: sum of the distances over the width."""
    return sum(abs(v) for v in x) / width


def check_profile(v, calc_id: str) -> float:
    """Developed width of one flute, after a check that the profile closes."""
    pitch, slope = v["pitch"], (v["pitch"] - v["top_flat"] - v["bottom_flat"]) / 2.0
    web = (max(slope, 0.0) ** 2 + v["depth"] ** 2) ** 0.5
    if slope < -0.02 * pitch or abs(web - v["web_flat"]) > 0.1 * web:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: top flat, bottom flat, web, depth and pitch do not fit together. No result is returned.",
            hint=f"With these flats, pitch and depth the web is about {web:.1f} mm.",
        )
    if v["depth"] > 76.2 * 1.001 and v["thickness"] < 0.85 * 0.999:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: a deck deeper than 76 mm needs at least 0.85 mm thickness. No result is returned.",
            hint="Use a thicker deck, or tests.",
        )
    return 2.0 * v["web_flat"] + v["top_flat"] + v["bottom_flat"]


def warping(v, widened: tuple[float, float, float] | None = None) -> tuple[float, float, float, float]:
    """D_1 to D_4 of appendix 1, section 1.4, in mm: a fastener in every, second, third and fourth valley.

    widened holds the top flat, bottom flat and web of section 1.6 for perforated deck. They count in the frame
    deflections (equations 1.4-7 to 1.4-10) only.
    """
    f, two_e, w, depth, d, t = (v[k] for k in ("top_flat", "bottom_flat", "web_flat", "depth", "pitch", "thickness"))
    e, r = two_e / 2.0, two_e / f
    fp, bp, wp = widened or (f, two_e, w)
    sp, ep = fp + bp + 2.0 * wp, bp / 2.0
    d11 = depth**2 / 3.0 * (2.0 * wp + 3.0 * fp)
    d12 = d11 / 2.0
    d22 = (depth / d) ** 2 / 12.0 * (sp * (4.0 * ep**2 - 2.0 * ep * fp + fp**2) + d**2 * (3.0 * fp + 2.0 * wp))

    def top(k):
        return 24.0 * f / k * (k / (4.0 * f**2 * (f + w))) ** 0.25

    def bottom(k):
        return 48.0 * e / k * (k / (16.0 * e**2 * (2.0 * e + w))) ** 0.25

    g1 = top(1.0 / (d22 - d12 / 2.0))
    g2 = 2.0 * top(1.0 / (r * d12 / 2.0 + d22)) + r * bottom(r / (r * d11 / 2.0 + d12))
    g3 = 2.0 * top(1.0 / ((0.5 + r) * d12 + d22)) + top(1.0 / ((0.5 + r) * d11 + d22 + d12 / 2.0))
    g3 += 2.0 * r * bottom(r / ((0.5 + r) * d11 + d12))
    g4 = 2.0 * top(1.0 / ((1.0 + 1.5 * r) * d12 + d22))
    g4 += 2.0 * top(1.0 / ((1.0 + 1.5 * r) * d11 + d22 + (1.0 + r / 2.0) * d12))
    g4 += r * (2.0 * bottom(r / ((1.0 + 1.5 * r) * d11 + d12)) + bottom(r / ((1.0 + 2.0 * r) * d11 + 2.0 * d12)))
    return tuple(g * f / (i * d * t**1.5) for i, g in enumerate((g1, g2, g3, g4), 1))


def mean_warping(x, pitch: float, values, calc_id: str) -> float:
    """Weighted mean of D over the flutes: each gap between two end fasteners counts with its number of flutes."""
    total, flutes = 0.0, 0
    places = sorted({round(p, 3) for p in x})
    for a, b in zip(places, places[1:], strict=False):
        n = round((b - a) / pitch)
        if n == 0 and b - a < 0.5 * pitch:
            continue
        if n > 4 or abs((b - a) / pitch - n) > 0.1:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: a gap of {b - a:.0f} mm at the panel end is not one to four flutes. No result is returned.",
                hint="Place the end fasteners in the valleys of the deck.",
            )
        total, flutes = total + n * values[n - 1], flutes + n
    return total / flutes


def flexibility(v, kind: str, table: dict[str, float], entered: str, thickness: float, calc_id: str) -> float:
    """Flexibility of a connection in mm/kN after D5.2, or the tested value."""
    if v[kind] == "tested":
        if v[entered] is None:
            raise CalcError(
                "missing_input",
                f"{calc_id}: {entered} is needed for a tested connection. No result is returned.",
                hint=f"Enter {entered} from the report of the manufacturer.",
            )
        return v[entered]
    return 28.8 * table[v[kind]] / (1000.0 * thickness**0.5)


def slip_constant(v, end: list[float], interior: list[float], s_f: float, s_s: float) -> float:
    """C of equation D5.1.1-2 for the thickness of the fluted sheet."""
    width = v["cover_width"]
    total = 2.0 * distribution(end, width) + (v["spans"] - 1.0) * distribution(interior, width)
    total += 2.0 * v["sidelap_connections"] * s_f / s_s
    return E_STEEL / 1e3 * v["thickness"] / width * 2.0 * v["panel_length"] / total * s_f


def perforated_stiffness(open_ratio: float) -> float:
    """k: shear stiffness of a perforated band over that of solid sheet, appendix 1.6 and its commentary."""
    return 1.0 - 2.175 * open_ratio if open_ratio < 0.2 else 0.9 + open_ratio**2 - 1.875 * open_ratio


def connection_params(cellular: bool = False) -> tuple[Param, ...]:
    """Fasteners of the diaphragm. Cellular deck has neither wood supports nor a lap factor."""
    supports = tuple(k for k in SUPPORT if not cellular or k != "wood_screw_or_nail")
    params = (
        Param(
            "support_connection",
            "Support fastener: arc spot weld, screw no. 12 or 14 into steel, or tested."
            if cellular
            else "Support fastener: arc spot weld, screw no. 12 or 14 into steel, wood screw or nail, or tested.",
            kind="choice",
            choices=(*supports, "tested"),
        ),
        Param(
            "sidelap_connection",
            "Side lap connection: arc spot weld, screw, button punch or tested.",
            kind="choice",
            choices=(*SIDELAP, "tested"),
        ),
        Param(
            "support_flexibility",
            "Tested flexibility of a support fastener.",
            unit="mm/kN",
            symbol="S_ft",
            required=False,
            **_POS,
        ),
        Param(
            "sidelap_flexibility",
            "Tested flexibility of a side lap connection.",
            unit="mm/kN",
            symbol="S_st",
            required=False,
            **_POS,
        ),
        Param(
            "lap",
            "Lap down: the support fastener at the side lap goes through both sheets in the valley. Lap up: it does not.",
            kind="choice",
            choices=("down", "up"),
            default="down",
            default_reason="The usual roof and floor deck.",
        ),
    )
    return params[:-1] if cellular else params
