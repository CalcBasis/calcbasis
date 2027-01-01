"""Calculation metadata schema.

A :class:`Calculation` is declared once and drives everything else: input
validation, applicability checks, ``describe_calculation``, the catalog and the
audit trail in each result.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Literal, get_args

from . import editions, threads
from .units import DIMENSIONLESS

Tier = Literal["open", "cloud", "enterprise"]
ParamKind = Literal["quantity", "choice", "table"]
LicenseStatus = Literal["public_domain", "method_cited", "own_derivation", "open_license"]
# "community_verification": verified by the test cases in this repository and open to checking by anyone
# (report_issue, GitHub issues). "reviewed": additionally checked by a named reviewer.
ReviewStatus = Literal["community_verification", "reviewed"]


@dataclass(frozen=True)
class Source:
    """Where a method comes from. We cite methods; we never copy standard text or tables."""

    title: str
    license_status: LicenseStatus
    publisher: str | None = None
    year: int | None = None
    section: str | None = None
    url: str | None = None
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if v is not None}


# A longer list of choices (for example the cities of a code) is not sent in full with every description.
MAX_LISTED_CHOICES = 200
EXAMPLE_CHOICES = 12


@dataclass(frozen=True)
class Param:
    """One input.

    ``unit`` is the canonical unit the formula receives the value in. Use
    ``"1"`` for dimensionless parameters; ``kind="choice"`` for enumerations.

    ``kind="table"`` is a list of rows (for example weld segments). Each row is
    an object whose fields are described by ``fields``; every field is a
    quantity that is unit-checked and range-checked like a top-level input.

    ``hard_min``/``hard_max`` reject (``out_of_scope``); ``soft_min``/``soft_max``
    only warn. Bounds are inclusive unless ``hard_min_exclusive`` is set.

    ``whole`` marks a count (bolts, shear planes, interfaces): a value that is
    not a whole number is rejected (``out_of_scope``).

    ``metric_thread`` marks the nominal diameter of a metric thread in mm: it may also be written as a thread
    size, "M12". ``thread_pitch_input`` names the input for the pitch of the same thread, if there is one, so
    that "M12x1.5" gives both. See :mod:`calcbasis.threads`.
    """

    name: str
    description: str
    unit: str = DIMENSIONLESS
    symbol: str | None = None
    kind: ParamKind = "quantity"
    choices: tuple[str, ...] = ()
    fields: tuple[Param, ...] = ()
    min_rows: int = 1
    max_rows: int = 200
    required: bool = True
    default: float | str | None = None
    default_reason: str | None = None
    hard_min: float | None = None
    hard_max: float | None = None
    hard_min_exclusive: bool = False
    soft_min: float | None = None
    soft_max: float | None = None
    range_reason: str | None = None
    whole: bool = False
    metric_thread: bool = False
    thread_pitch_input: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in get_args(ParamKind):
            # An unknown kind would skip the unit, range and whole number checks without a message.
            raise ValueError(
                f'Param "{self.name}": unknown kind "{self.kind}". Use one of: {", ".join(get_args(ParamKind))}; '
                "a count is a quantity with whole=True."
            )
        if self.whole and self.kind != "quantity":
            raise ValueError(f'Param "{self.name}": only a quantity can be a whole number.')
        if self.metric_thread and (self.kind != "quantity" or self.unit != threads.UNIT):
            raise ValueError(f'Param "{self.name}": only a quantity in {threads.UNIT} can be a metric thread size.')
        if self.thread_pitch_input and not self.metric_thread:
            raise ValueError(f'Param "{self.name}": thread_pitch_input needs metric_thread=True.')
        if self.default is not None and not self.default_reason:
            raise ValueError(f'Param "{self.name}": a default needs a default_reason (PRD FR-3).')
        if self.kind == "choice" and not self.choices:
            raise ValueError(f'Param "{self.name}": kind="choice" needs choices.')
        if self.kind == "table":
            if not self.fields:
                raise ValueError(f'Param "{self.name}": kind="table" needs fields.')
            if any(f.kind != "quantity" for f in self.fields):
                raise ValueError(f'Param "{self.name}": table fields must be quantities.')
            if any(f.metric_thread for f in self.fields):
                raise ValueError(f'Param "{self.name}": a table field cannot be given as a thread size.')
            if self.default is not None:
                raise ValueError(f'Param "{self.name}": a table cannot have a default.')

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "name": self.name,
            "description": self.description,
            "kind": self.kind,
            "required": self.required and self.default is None,
        }
        if self.symbol:
            out["symbol"] = self.symbol
        if self.kind == "choice":
            if len(self.choices) > MAX_LISTED_CHOICES:
                out["choices"] = list(self.choices[:EXAMPLE_CHOICES])
                out["choices_total"] = len(self.choices)
                out["choices_note"] = (
                    f"The first {EXAMPLE_CHOICES} of {len(self.choices)} choices. Pass the name you need: when it is not "
                    "in the list, the error gives the closest names."
                )
            else:
                out["choices"] = list(self.choices)
        elif self.kind == "table":
            out["row_fields"] = [f.to_dict() for f in self.fields]
            out["min_rows"] = self.min_rows
            out["max_rows"] = self.max_rows
        else:
            out["unit"] = self.unit
            limits: dict[str, Any] = {}
            if self.hard_min is not None:
                limits["hard_min"] = self.hard_min
                limits["hard_min_exclusive"] = self.hard_min_exclusive
            if self.hard_max is not None:
                limits["hard_max"] = self.hard_max
            if self.soft_min is not None:
                limits["soft_min"] = self.soft_min
            if self.soft_max is not None:
                limits["soft_max"] = self.soft_max
            if limits:
                limits["unit"] = self.unit
                if self.range_reason:
                    limits["reason"] = self.range_reason
                out["range"] = limits
            if self.whole:
                out["whole_number"] = True
            if self.metric_thread:
                out["also_accepts"] = 'a metric thread size, for example "M12"' + (
                    f', or "M12x1.5", which also gives "{self.thread_pitch_input}"' if self.thread_pitch_input else ""
                )
        if self.default is not None:
            out["default"] = {"value": self.default, "reason": self.default_reason}
            if self.kind == "quantity":
                out["default"]["unit"] = self.unit
        return out


@dataclass(frozen=True)
class Output:
    """One result or intermediate value, returned in ``unit`` unless the caller asks otherwise."""

    name: str
    description: str
    unit: str = DIMENSIONLESS
    symbol: str | None = None
    intermediate: bool = False

    def __post_init__(self) -> None:
        if not self.unit:
            # A dimensionless output is always reported with the unit "1", also when declared with "".
            object.__setattr__(self, "unit", DIMENSIONLESS)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"name": self.name, "description": self.description, "unit": self.unit}
        if self.symbol:
            out["symbol"] = self.symbol
        return out


@dataclass(frozen=True)
class Check:
    """A cross-parameter applicability condition.

    ``passes`` receives the canonical input values and returns True when the
    condition holds. ``severity="hard"`` rejects the request; ``"soft"`` warns.
    """

    id: str
    severity: Literal["hard", "soft"]
    description: str
    passes: Callable[[Mapping[str, Any]], bool]
    hint: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out = {"id": self.id, "severity": self.severity, "description": self.description}
        if self.hint:
            out["hint"] = self.hint
        return out


class Context:
    """Passed to the formula so it can raise warnings and record defaults it resolved."""

    def __init__(self) -> None:
        self.warnings: list[dict[str, Any]] = []
        self.defaults_used: list[dict[str, Any]] = []

    def warn(self, code: str, message: str) -> None:
        self.warnings.append({"code": code, "message": message})

    def default_used(self, param: str, value: Any, unit: str | None, reason: str) -> None:
        entry: dict[str, Any] = {"param": param, "value": value, "reason": reason}
        if unit:
            entry["unit"] = unit
        self.defaults_used.append(entry)


Formula = Callable[[Mapping[str, Any], Context], Mapping[str, float]]


@dataclass(frozen=True)
class Calculation:
    """A versioned, documented, checkable calculation."""

    id: str
    name: str
    version: str
    summary: str
    inputs: tuple[Param, ...]
    outputs: tuple[Output, ...]
    formula: Formula
    sources: tuple[Source, ...]
    formulas: tuple[str, ...] = ()
    assumptions: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    checks: tuple[Check, ...] = ()
    keywords: tuple[str, ...] = ()
    tier: Tier = "open"
    review_status: ReviewStatus = "community_verification"
    related: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.sources:
            raise ValueError(f"{self.id}: at least one source is required.")
        names = [p.name for p in self.inputs]
        if len(names) != len(set(names)):
            raise ValueError(f"{self.id}: duplicate input names.")
        for param in self.inputs:
            if param.thread_pitch_input and param.thread_pitch_input not in names:
                raise ValueError(f'{self.id}: thread_pitch_input "{param.thread_pitch_input}" is not an input.')
        out_names = [o.name for o in self.outputs]
        if len(out_names) != len(set(out_names)):
            raise ValueError(f"{self.id}: duplicate output names.")

    @property
    def pack(self) -> str:
        return self.id.split("/", 1)[0]

    def input(self, name: str) -> Param:
        for param in self.inputs:
            if param.name == name:
                return param
        raise KeyError(name)

    def output(self, name: str) -> Output:
        for out in self.outputs:
            if out.name == name:
                return out
        raise KeyError(name)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "tier": self.tier,
            "availability": "available",
            "summary": self.summary,
        }

    @property
    def old_edition(self) -> str | None:
        """One line for a list of calculations when this one follows a superseded edition."""
        return editions.short_notice(self.sources)

    def describe(self) -> dict[str, Any]:
        """Everything an agent needs before calling ``run`` (describe_calculation)."""
        return {
            **self.summary_dict(),
            "review_status": self.review_status,
            "inputs": [p.to_dict() for p in self.inputs],
            "outputs": [o.to_dict() for o in self.outputs if not o.intermediate],
            "intermediates": [o.to_dict() for o in self.outputs if o.intermediate],
            "formulas": list(self.formulas),
            "assumptions": list(self.assumptions),
            "limitations": list(self.limitations),
            "applicability_checks": [c.to_dict() for c in self.checks],
            "sources": [s.to_dict() for s in self.sources],
            "related": list(self.related),
            "input_format": (
                'Dimensioned inputs must carry a unit: {"value": 12, "unit": "mm"} or "12 mm". '
                "Any compatible unit is accepted. Dimensionless inputs may be plain numbers. "
                'An input with also_accepts takes that form too, for example the thread size "M12". '
                'Table inputs are a list of objects, one per row, for example [{"x1": "0 mm", "y1": "0 mm"}].'
            ),
        }


@dataclass(frozen=True, slots=True)
class LazyCalculation:
    """What search and the listings need to know about a calculation whose module is not imported yet.

    The hosted engine registers these instead of importing every module (scripts/bundle_engine.py): the
    registry imports ``module`` when the calculation is described or run.
    """

    id: str
    name: str
    version: str
    tier: Tier
    summary: str
    module: str
    methods: tuple[str, ...] = ()  # titles of the sources
    keywords: tuple[str, ...] = ()
    related: tuple[str, ...] = ()
    old_edition: str | None = None  # Calculation.old_edition

    @classmethod
    def of(cls, calc: Calculation, module: str) -> LazyCalculation:
        return cls(
            id=calc.id,
            name=calc.name,
            version=calc.version,
            tier=calc.tier,
            summary=calc.summary,
            module=module,
            methods=tuple(source.title for source in calc.sources),
            keywords=calc.keywords,
            related=calc.related,
            old_edition=calc.old_edition,
        )

    def summary_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "tier": self.tier,
            "availability": "available",
            "summary": self.summary,
        }


@dataclass(frozen=True)
class PlannedCalculation:
    """A catalog entry for a calculation that this open-source engine cannot run by itself.

    The public catalog lists every calculation, including closed-tier ones (PRD section 11.5),
    so that an agent knows what exists and where it is offered. No code is attached.

    ``availability`` is "planned" (not released anywhere yet) or "hosted" (released on the hosted
    service, where the closed-tier pack is loaded next to the open one).
    """

    id: str
    name: str
    tier: Tier
    summary: str
    methods: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    related: tuple[str, ...] = ()
    availability: str = "planned"

    def __post_init__(self) -> None:
        if self.availability not in ("planned", "hosted"):
            raise ValueError(f"{self.id}: availability must be 'planned' or 'hosted'.")

    @property
    def pack(self) -> str:
        return self.id.split("/", 1)[0]

    @property
    def old_edition(self) -> str | None:
        return editions.short_notice(methods=self.methods)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "tier": self.tier,
            "availability": self.availability,
            "summary": self.summary,
        }

    def describe(self) -> dict[str, Any]:
        return {
            **self.summary_dict(),
            "methods": list(self.methods),
            "related": list(self.related),
            "note": (
                "Available on the hosted service only. Call describe_calculation there for its inputs, outputs, "
                "formulas, limits and sources; the implementation is closed-source."
                if self.availability == "hosted"
                else "Planned. This calculation cannot be run yet; inputs, outputs, limits and verification cases "
                "will be published in the catalog when it is released."
            ),
        }
