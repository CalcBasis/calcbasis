"""mechanical/X-2009 — stages with heat balances (Ponchon and Savarit)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2009"


PONCHON = own(
    "Stages with heat balances",
    "Balances of substance and heat over the top or the bottom of the column: liquid, vapour and a fixed difference point lie on one line of the enthalpy diagram.",
)


def _line(points):
    def value(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return points[-1][1]

    return value


class _Diagram:
    def __init__(self, rows):
        xs, ys = [r["liquid_fraction"] for r in rows], [r["vapor_fraction"] for r in rows]
        pairs = list(zip(xs, ys, strict=True))
        if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(pairs, pairs[1:], strict=False)):
            raise value_error(CALC_ID, "x and y must rise from row to row.", "Sort the table; take out double points.")
        if pairs[0] != (0.0, 0.0) or pairs[-1] != (1.0, 1.0):
            raise value_error(CALC_ID, "the table must run from x = y = 0 to x = y = 1.", "Add the pure components.")
        if any(y <= x for x, y in pairs[1:-1]):
            raise scope_error(
                CALC_ID,
                "the vapour is not richer than the liquid everywhere.",
                "The light component must be the one that is richer in the vapour, without an azeotrope.",
            )
        self.xs, self.ys = xs, ys
        self.vapor_of = _line(pairs)
        self.liquid_of = _line([(y, x) for x, y in pairs])
        self.h = _line([(r["liquid_fraction"], r["liquid_enthalpy"]) for r in rows])
        self.H = _line([(r["vapor_fraction"], r["vapor_enthalpy"]) for r in rows])
        if any(self.H(z) <= self.h(z) for z in (*xs, *ys)):
            raise value_error(
                CALC_ID,
                "the vapour must hold more heat than the liquid of the same composition.",
                "Check the enthalpies.",
            )

    def meet(self, x, pole_x, pole_h):
        """Vapour on the line from the boiling liquid x to a pole above or below."""
        start = self.h(x)

        def gap(y):
            return start + (pole_h - start) * (y - x) / (pole_x - x) - self.H(y)

        return bisect(gap, x, pole_x)

    def up(self, x, pole_x, pole_h):
        """Vapour that rises to a stage below the feed: on the line from the pole of the bottoms through the liquid."""
        start = self.h(x)

        def gap(y):
            return start + (start - pole_h) * (y - x) / (x - pole_x) - self.H(y)

        return bisect(gap, x, 1.0) if gap(1.0) > 0.0 else 1.0


def _formula(v, ctx):
    d = _Diagram(v["data"])
    zf, xd, xw, hf = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"], v["feed_enthalpy"]
    if not xw < zf < xd:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    share = (zf - xw) / (xd - xw)
    hd, latent = d.h(xd), d.H(xd) - d.h(xd)

    def tie(x, at):
        # Enthalpy on the line through a liquid and the vapour in equilibrium with it
        y = d.vapor_of(x)
        return d.h(x) + (d.H(y) - d.h(x)) * (at - x) / (y - x)

    # Least reflux: the highest pole that a tie line reaches, right of the feed directly, left of it over the bottoms
    middle = bisect(lambda x: hf - tie(x, zf), 1e-9, 1.0 - 1e-9)
    grid = [xw + (xd - xw) * i / 1000.0 for i in range(1, 1000)] + [x for x in d.xs if xw < x < xd] + [middle]
    pole = d.H(xd)
    for x in grid:
        if x >= middle and d.vapor_of(x) < xd:
            pole = max(pole, tie(x, xd))
        if xw < x <= middle:
            pole = max(pole, (hf - (1.0 - share) * tie(x, xw)) / share)
    least = (pole - hd) / latent - 1.0
    if least <= 1e-9:
        raise scope_error(
            CALC_ID, "a single flash reaches this distillate; no column is needed.", "Check the purities."
        )
    if one_of(CALC_ID, v, "reflux_ratio", "reflux_factor") == "reflux_factor":
        reflux = v["reflux_factor"] * least
    else:
        reflux = v["reflux_ratio"]
    if reflux <= least * (1.0 + 1e-6):
        raise scope_error(CALC_ID, f"the reflux is not above the least one, {least:.5g}.", "Raise it.")
    top = hd + (reflux + 1.0) * latent
    bottom = (hf - top * share) / (1.0 - share)

    def count(step):
        y, n, x_old = xd, 0, xd
        while n < 500:
            x = d.liquid_of(y)
            n += 1
            if x <= xw:
                return n - 1 + (x_old - xw) / (x_old - x)
            x_old, y = x, step(x, n)
        raise scope_error(CALC_ID, "more than 500 stages.", "Raise the reflux.")

    # The line through both poles and the feed: the feed belongs where the liquid passes it.
    change = bisect(lambda x: bottom + (top - bottom) * (x - xw) / (xd - xw) - d.h(x), xw, xd)
    feed_stage = [0]

    def step(x, n):
        if x > change:
            return d.meet(x, xd, top)
        feed_stage[0] = feed_stage[0] or n
        return d.up(x, xw, bottom)

    stages = count(step)
    cooling = (top - hd) * share
    heating = cooling + hd * share + d.h(xw) * (1.0 - share) - hf
    out = {
        "minimum_reflux": least,
        "used_reflux": reflux,
        "stages": stages,
        "feed_stage": feed_stage[0] or math.ceil(stages),
        "least_stages": count(lambda x, n: x),
        "condenser_heat": cooling,
        "reboiler_heat": heating,
    }
    if v["feed"] is not None:
        out["condenser_duty"], out["reboiler_duty"] = v["feed"] * cooling / 3.6, v["feed"] * heating / 3.6
    if len(v["data"]) < 8:
        ctx.warn("few_points", "Fewer than 8 points: the straight lines between them can change the count much.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Column of two components with heat balances: stages, reflux and duties from an enthalpy diagram "
            "(Ponchon-Savarit)"
        ),
        version="1.0.0",
        summary=(
            "Ideal stages, feed stage, least reflux, least stages and duties of a column for two components when "
            "the flows change from tray to tray, from a table of equilibrium and enthalpies."
        ),
        keywords=(
            "Ponchon-Savarit",
            "enthalpy concentration diagram distillation",
            "heat balance tray by tray",
            "distillation non-constant molar overflow",
            "difference point distillation",
            "焓浓图",
            "Ponchon-Savarit 法",
            "焓浓图 理论板数",
            "非恒摩尔流 精馏",
            "差点 精馏",
        ),
        inputs=(
            Param(
                "data",
                "Equilibrium with the enthalpies of boiling liquid and saturated vapour, from pure heavy to pure light component; straight lines in between.",
                kind="table",
                min_rows=3,
                max_rows=40,
                fields=(
                    fraction("liquid_fraction", "Mole fraction of the light component in the liquid.", "x"),
                    fraction("vapor_fraction", "The same in the vapour in equilibrium.", "y"),
                    Param(
                        "liquid_enthalpy",
                        "Enthalpy of the boiling liquid with the fraction x.",
                        unit="kJ/mol",
                        symbol="h",
                        hard_min=-1000.0,
                        hard_max=1000.0,
                    ),
                    Param(
                        "vapor_enthalpy",
                        "Enthalpy of the saturated vapour with the fraction y.",
                        unit="kJ/mol",
                        symbol="H",
                        hard_min=-1000.0,
                        hard_max=1000.0,
                    ),
                ),
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("distillate_fraction", "The same in the distillate.", "x_D"),
            inner_fraction("bottoms_fraction", "The same in the bottoms.", "x_W"),
            Param(
                "feed_enthalpy",
                "Enthalpy of the feed, on the same basis as the table.",
                unit="kJ/mol",
                symbol="h_F",
                hard_min=-1000.0,
                hard_max=1000.0,
            ),
            positive("reflux_ratio", "Reflux over distillate.", "1", "R", required=False, hard_max=1000.0),
            positive(
                "reflux_factor", "Reflux over the least reflux, above 1.", "1", "f_R", required=False, hard_max=100.0
            ),
            positive("feed", "Flow of the feed.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("used_reflux", "Reflux ratio.", "1", "R_u"),
            Output("stages", "Ideal stages with the reboiler; the last one is counted as a part.", "1", "N_S"),
            Output("feed_stage", "Stage of the feed, counted from the top.", "1", "N_F"),
            Output("least_stages", "Ideal stages at total reflux.", "1", "N_m"),
            Output("condenser_heat", "Heat out of the condenser for each mole of feed.", "kJ/mol", "q_C"),
            Output("reboiler_heat", "Heat into the reboiler for each mole of feed.", "kJ/mol", "q_R"),
            Output("condenser_duty", "Heat out of the condenser.", "kW", "Q_C"),
            Output("reboiler_duty", "Heat into the reboiler.", "kW", "Q_R"),
        ),
        formulas=(
            "H_D = h(x_D) + (R + 1)·[H(x_D) − h(x_D)]",
            "D/F = (x_F − x_W)/(x_D − x_W), W/F = 1 − D/F",
            "H_W = [h_F − H_D·D/F]/(W/F)",
            "stage: x_n in equilibrium with y_n",
            "y_n+1: on the line from (x_n, h_n) to (x_D, H_D), below the feed to (x_W, H_W), where it meets H(y)",
            "R_m: smallest R for which no tie line runs into the difference point",
            "q_C = (H_D − h(x_D))·D/F, q_R = q_C + h(x_D)·D/F + h(x_W)·W/F − h_F",
            "Q = F·q",
        ),
        assumptions=(
            "Total condenser with boiling reflux, ideal stages, no heat losses.",
            "Straight lines between the points of the table.",
            "The feed enters at the best stage.",
        ),
        limitations=(
            "The enthalpies of the table, of the feed and of the products need the same reference state.",
            "Take many points where the equilibrium curve bends; with few points the count is rough.",
            "No azeotrope between bottoms and distillate.",
        ),
        sources=(PONCHON,),
        related=(
            "mechanical/X-1109",
            "mechanical/X-2003",
            "mechanical/X-7006",
            "mechanical/S-4011",
        ),
        formula=_formula,
    )
)
