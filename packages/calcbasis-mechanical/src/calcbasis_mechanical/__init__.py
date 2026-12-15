"""CalcBasis mechanical domain pack. Importing this module registers its calculations."""

from . import planned, threaded, welds  # noqa: F401  (import registers the calculations)
from .presentation import CATALOG_PRESENTATION  # noqa: F401  (read by calcbasis.catalog)

__version__ = "0.1.0.dev0"
