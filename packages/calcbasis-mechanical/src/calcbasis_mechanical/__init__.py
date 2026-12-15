"""CalcBasis mechanical domain pack. Importing this module registers its calculations."""

from . import piping, planned, threaded, welds  # noqa: F401  (import registers the calculations)
from .changes import CATALOG_CHANGES  # noqa: F401  (read by calcbasis.catalog)
from .presentation import CATALOG_PRESENTATION  # noqa: F401  (read by calcbasis.catalog)

__version__ = "0.1.0.dev0"
