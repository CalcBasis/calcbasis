"""Steady state and small changes of a column for two components with constant molar flows.

Stages are counted from the bottom: stage 1 is the reboiler, the condenser is total. All flows are per mole of feed.
"""

from __future__ import annotations

from calcbasis import Param, Source

from ._common import bisect, inner_fraction, own, scope_error, value_error

SKOGESTAD = Source(
    title="Dynamics and control of distillation columns: a tutorial introduction",
    publisher="S. Skogestad, Trans IChemE 75 A, 539-562",
    year=1997,
    license_status="method_cited",
    url="https://skoge.folk.ntnu.no/publications/1997/dist_plenary/submitted_version/dist_plenary.pdf",
    note="Time constants, gains and relative gain, with the example column A of 41 stages.",
)
STATE = own(
    "Stage by stage balance of a binary column",
    "Constant molar flows and relative volatility; the derivatives are carried along from stage to stage.",
)


def column_inputs() -> tuple[Param, ...]:
    count = {"unit": "1", "whole": True, "hard_max": 200.0}
    return (
        Param(
            "relative_volatility",
            "Relative volatility of the light component, constant.",
            symbol="α",
            hard_min=1.0,
            hard_min_exclusive=True,
            hard_max=1000.0,
        ),
        Param(
            "stages", "Ideal stages with the reboiler, without the total condenser.", symbol="N", hard_min=2.0, **count
        ),
        Param("feed_stage", "Stage of the feed, counted from the reboiler as 1.", symbol="N_F", hard_min=2.0, **count),
        inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "z_F"),
        inner_fraction("distillate_fraction", "The same in the distillate.", "x_D"),
        inner_fraction("bottoms_fraction", "The same in the bottoms.", "x_B"),
        Param(
            "feed_liquid",
            "Share of the feed that is liquid.",
            unit="1",
            symbol="q_F",
            default=1.0,
            default_reason="boiling liquid",
            hard_min=0.0,
            hard_max=1.0,
        ),
    )


class Column:
    """Reflux and boilup that give the products, and the liquid of every stage."""

    def __init__(self, calc_id, v):
        self.alpha, self.n, self.feed = v["relative_volatility"], round(v["stages"]), round(v["feed_stage"])
        self.z, self.xd, self.xb, self.q = (
            v["feed_fraction"],
            v["distillate_fraction"],
            v["bottoms_fraction"],
            v["feed_liquid"],
        )
        if not self.xb < self.z < self.xd:
            raise value_error(calc_id, "the feed must lie between bottoms and distillate.", "Check the fractions.")
        if self.feed > self.n:
            raise value_error(calc_id, "the feed stage lies above the column.", "Count the stages from the reboiler.")
        if min(self.xb, 1.0 - self.xd) < 1e-6:
            raise scope_error(calc_id, "products purer than 1 ppm are beyond this calculation.", "Take a lower purity.")
        self.top = (self.z - self.xb) / (self.xd - self.xb)  # distillate over feed

        def gap(reflux):
            return self._walk(reflux)[-1] - self.xd

        low = max(1e-9, self.top * -1.0 + (1.0 - self.q) + 1e-9)
        if gap(1e4) <= 0.0:
            raise scope_error(
                calc_id,
                "the stages are too few for these products at any reflux.",
                "Take more stages or a lower purity.",
            )
        self.reflux = bisect(gap, low, 1e4)
        self.boilup = self.reflux + self.top - (1.0 - self.q)
        self.liquid = self._walk(self.reflux)[:-1]
        if len(self.liquid) < self.n or abs(gap(self.reflux)) > 1e-6:
            raise scope_error(
                calc_id,
                "this column cannot make exactly these products with the feed on this stage.",
                "Move the feed, or take fewer stages or purer products.",
            )

    def vapor(self, x):
        return self.alpha * x / (1.0 + (self.alpha - 1.0) * x)

    def _walk(self, reflux):
        """Liquid of the stages from the reboiler up and the vapour of the last one; it ends at a pinch."""
        d, b = self.top, 1.0 - self.top
        below, rising = reflux + self.q, reflux + d
        boilup = rising - (1.0 - self.q)
        x, out = self.xb, [self.xb]
        for stage in range(1, self.n):
            y = self.vapor(x)
            if stage < self.feed:
                x = (boilup * y + b * self.xb) / below
            else:
                x = (rising * y - d * self.xd) / reflux
            if not 0.0 < x < 1.0:
                return [*out, 0.0 if x <= 0.0 else 1.0]
            out.append(x)
        return [*out, self.vapor(x)]

    def changes(self):
        """Change of the liquid of every stage and of the distillate for more reflux and for more boilup, per mole of feed."""
        reflux, boilup, q = self.reflux, self.boilup, self.q
        d, b, xb = self.top, 1.0 - self.top, self.xb
        rising = boilup + 1.0 - q
        # Derivatives with respect to the bottoms fraction, the reflux and the boilup
        dd, db = (0.0, -1.0, 1.0), (0.0, 1.0, -1.0)
        product = [-(db[k] * xb + b * (k == 0)) for k in range(3)]  # of D·x_D = z − B·x_B
        rows = [(1.0, 0.0, 0.0)]
        for stage in range(1, self.n):
            x, slope = self.liquid[stage - 1], self.alpha / (1.0 + (self.alpha - 1.0) * self.liquid[stage - 1]) ** 2
            y, up = self.vapor(x), self.liquid[stage]
            last = rows[-1]
            if stage < self.feed:
                rows.append(
                    tuple(
                        (boilup * slope * last[k] + (k == 2) * y - product[k] - (k == 1) * up) / (reflux + q)
                        for k in range(3)
                    )
                )
            else:
                rows.append(
                    tuple(
                        (rising * slope * last[k] + (k == 2) * y - product[k] - (k == 1) * up) / reflux
                        for k in range(3)
                    )
                )
        x, last = self.liquid[-1], rows[-1]
        slope = self.alpha / (1.0 + (self.alpha - 1.0) * x) ** 2
        # The vapour of the last stage is the distillate: D·y_N = z − B·x_B
        rest = [d * slope * last[k] + dd[k] * self.vapor(x) - product[k] for k in range(3)]
        out = []
        for k in (1, 2):
            shift = -rest[k] / rest[0]
            stages = [row[0] * shift + row[k] for row in rows]
            out.append((stages, slope * stages[-1]))
        return out
