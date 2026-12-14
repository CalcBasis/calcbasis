"""CalcBasis core engine.

Runtime-independent: no Cloudflare, HTTP or MCP imports here. The same package
runs locally (stdio), in a Python Worker (Pyodide) and in a container.
"""

from ._version import ENGINE_VERSION
from .errors import CalcError
from .model import Calculation, Check, Output, Param, PlannedCalculation, Source
from .registry import Registry, default_registry, register, register_planned
from .runner import run

__version__ = ENGINE_VERSION

__all__ = [
    "ENGINE_VERSION",
    "CalcError",
    "Calculation",
    "Check",
    "Output",
    "Param",
    "PlannedCalculation",
    "Registry",
    "Source",
    "default_registry",
    "register",
    "register_planned",
    "run",
]
