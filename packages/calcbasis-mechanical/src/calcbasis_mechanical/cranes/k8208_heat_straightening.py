"""mechanical/K-8208 — sag of an old crane girder and heating to lift it again."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8208"


def _spots(count, pitch, span):
    """Places of the heated strips, even about midspan."""
    return [span / 2.0 + (i - (count - 1) / 2.0) * pitch for i in range(count)]


def _reach(count, pitch, span, place):
    """Lift at a place for a kink of 1 rad at each strip."""
    return sum(min(x, place) * (span - max(x, place)) / span for x in _spots(count, pitch, span))


def _formula(v, ctx):
    span, pitch, count = v["span"], v["pitch"], round(v["strips"])
    if (count - 1) * pitch >= span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the strips do not fit on the span.", hint="Lower strips or pitch."
        )
    place = span / 4.0 if v["position"] is None else v["position"]
    if place > span:
        raise CalcError("invalid_value", f"{CALC_ID}: the place lies outside the span.", hint="Lower position.")
    kink = v["shortening"] / v["depth"]  # rad
    middle = _reach(count, pitch, span, span / 2.0)
    wanted = v["sag"] + v["wanted_camber"]
    lift = kink * middle * 1000.0
    out = {
        "sag_share": v["sag"] / (span * 1000.0) * 1000.0,
        "wanted_lift": wanted,
        "kink": kink * 1000.0,
        "lift": lift,
        "camber_after": lift - v["sag"],
        "place_lift": kink * _reach(count, pitch, span, place) * 1000.0,
        "needed_shortening": max(wanted, 0.0) / 1000.0 / middle * v["depth"],
    }
    if wanted > 0.0:
        for n in range(1, 201):
            if (n - 1) * pitch >= span:
                break
            if kink * _reach(n, pitch, span, span / 2.0) * 1000.0 >= wanted * (1.0 - 1e-9):
                out["needed_strips"] = float(n)
                break
        if "needed_strips" not in out:
            ctx.warn("not_enough", "Strips at this pitch cannot give the wanted lift.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat straightening of a sagging crane girder",
        version="1.0.0",
        summary="Lift of a crane girder that sags for good, from heated strips at the bottom flange that shrink when they cool: kink at each strip, lift, number of strips and shortening that is needed.",
        keywords=(
            "heat straightening crane girder",
            "sagging crane girder repair camber",
            "flame straightening number of heat strips",
            "permanent sag of overhead crane girder",
            "主梁 下挠 火焰 矫正",
            "火焰 矫正 加热 点数",
            "主梁 永久 下挠 修复",
            "行车 大梁 塌腰 矫正",
        ),
        inputs=(
            positive("span", "Span of the girder.", "m", "l"),
            Param(
                "sag",
                "Lasting sag at midspan below the level line, without load. Negative if there is still camber.",
                unit="mm",
                symbol="s",
                required=True,
            ),
            optional_zero("wanted_camber", "Wanted camber at midspan after the work.", "mm", "c_w", "level girder"),
            Param(
                "strips",
                "Number of heated strips, even about midspan.",
                unit="1",
                symbol="n",
                required=True,
                whole=True,
                hard_min=1,
                hard_max=200,
            ),
            positive("pitch", "Distance of the strips.", "m", "p"),
            positive(
                "shortening",
                "Shortening of the bottom flange at one strip after cooling, from your own trial.",
                "mm",
                "w",
            ),
            positive(
                "depth",
                "Distance of the bottom flange from the line about which the girder kinks, near the top flange.",
                "mm",
                "h",
            ),
            Param(
                "position",
                "Distance from a support for the lift at one more place. Without it the quarter point is used.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("wanted_lift", "Lift that is needed at midspan.", "mm", "Δ"),
            Output("lift", "Lift from the given strips.", "mm", "u"),
            Output("camber_after", "Camber after the work. Negative: the girder still sags.", "mm", "c"),
            Output("needed_strips", "Smallest number of strips for the wanted lift.", "1", "n_n"),
            Output("needed_shortening", "Shortening at each strip for the wanted lift.", "mm", "w_n"),
            Output("kink", "Kink of the girder at each strip.", "mrad", "φ"),
            Output("place_lift", "Lift at the distance x.", "mm", "u_x"),
            Output("sag_share", "Sag for each metre of span.", "mm/m", "ζ"),
        ),
        formulas=(
            "Δ = s + c_w, ζ = s/l",
            "φ = w/h, x_i = l/2 + [i − (n + 1)/2]·p",
            "u_x = φ·Σ min(x_i, x)·[l − max(x_i, x)]/l",
            "u = u_x at x = l/2, c = u − s",
            "w_n = Δ·h/Σ[min(x_i, l − x_i)/2]",
            "n_n: smallest n with u(n) ≥ Δ",
        ),
        assumptions=(
            "The girder rests on two supports and turns at each strip by the same small angle.",
            "Each strip runs over the bottom flange, and the webs are heated in a wedge above it.",
        ),
        limitations=(
            "The shortening depends on heat, width of the strip, plate and restraint. Heat one strip, let it cool and measure before you plan the rest.",
            "Heat leaves stress in the flange, and the girder loses a part of the lift under the first loads.",
            "Too much heat or water on hot steel can spoil it. Follow a tested welding and heating procedure.",
            "A sag often has a cause, such as overload or cracks. Find it first, and test the crane with load afterwards.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-2503",
            "mechanical/K-2501",
            "mechanical/K-8203",
        ),
        formula=_formula,
    )
)
