"""Shared parts of G-1003 and G-1004: load effects and their combination by EN 1990."""

from __future__ import annotations

from calcbasis import CalcError, Param

from ..loads.l1008_representative_values import FACTORS

IMPOSED = tuple(k for k in FACTORS if k.startswith(("imposed", "traffic")))
SNOW = tuple(k for k in FACTORS if k.startswith("snow"))
ROOF = "imposed_h_roof"
CODES = {"none": 0, "imposed": 1, "snow": 2, "wind": 3, "temperature": 4}
CODE_TEXT = "1 imposed, 2 snow, 3 wind, 4 temperature, 0 none"


def variables(v, calc_id):
    """Name, (ψ0, ψ1, ψ2) and possible effects of each variable action that was given."""
    out = []
    for name, kinds, effects in (
        ("imposed", v["imposed_category"], ("imposed_effect",)),
        ("snow", v["snow_site"], ("snow_effect",)),
        ("wind", "wind", ("wind_effect", "wind_effect_reverse")),
        ("temperature", "temperature", ("temperature_effect", "temperature_effect_reverse")),
    ):
        values = tuple(v[e] for e in effects if v[e] is not None)
        if not values:
            continue
        if kinds is None:
            which = "imposed_category" if name == "imposed" else "snow_site"
            raise CalcError(
                "missing_input",
                f"{calc_id}: {name}_effect needs {which}, which sets its ψ factors. No result is returned.",
                hint=f"Enter {which}.",
            )
        out.append((name, FACTORS[kinds], values, kinds))
    return out


def together(actions, leader):
    """Actions that act with the leading one: imposed load on a category H roof goes with neither snow nor wind."""
    roof = any(a[3] == ROOF for a in actions)
    if roof and leader == "imposed":
        return [a for a in actions if a[0] not in ("snow", "wind")]
    if roof and leader in ("snow", "wind"):
        return [a for a in actions if a[0] != "imposed"]
    return actions


def worst(values, sign):
    """Largest contribution in the direction of sign, 0 when all of them relieve."""
    return max(0.0, *(sign * x for x in values))


def combine(actions, leader, sign, lead_index, other_index):
    """Σ of the variable part for one leading action; index 0, 1, 2 picks ψ and None the full value."""
    total = 0.0
    for name, psi, values, _ in together(actions, leader):
        index = lead_index if name == leader else other_index
        total += (1.0 if index is None else psi[index]) * worst(values, sign)
    return total


def leading_code(actions, leader, sign):
    """Code of the leading action, 0 when it only relieves."""
    return next((CODES[a[0]] for a in actions if a[0] == leader and worst(a[2], sign) > 0.0), 0)


def _effect(name, description, symbol, **extra):
    return Param(name, description, symbol=symbol, required=False, **extra)


PERMANENT = (
    Param("permanent_effect", "Effect of the self-weight and other permanent loads, with its sign.", symbol="G_1"),
    _effect(
        "second_permanent_effect",
        "Effect of a permanent load from another source, such as earth or water, that may act against the first.",
        "G_2",
    ),
)
VARIABLE = (
    _effect("imposed_effect", "Effect of the imposed load, with its sign.", "Q_i"),
    Param(
        "imposed_category",
        "Category of the imposed load, for its ψ factors.",
        kind="choice",
        choices=IMPOSED,
        required=False,
    ),
    _effect("snow_effect", "Effect of snow.", "Q_s"),
    Param("snow_site", "Site of the snow load, for its ψ factors.", kind="choice", choices=SNOW, required=False),
    _effect("wind_effect", "Effect of wind.", "Q_w"),
    _effect("wind_effect_reverse", "Effect of wind from the opposite side or of uplift.", "Q_w2"),
    _effect("temperature_effect", "Effect of a rise in temperature.", "Q_t"),
    _effect("temperature_effect_reverse", "Effect of a fall in temperature.", "Q_t2"),
)
