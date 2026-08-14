"""Coupled occupancy ledger — Phase 0 foundation."""

from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.schema import CampaignClaim, OccupancyRow
from basin_ledger.core.taxonomies import TaxonomySet, load_taxonomies

__version__ = "0.1.0"

__all__ = [
    "CampaignClaim",
    "OccupancyRow",
    "TaxonomySet",
    "in_forbidden_region",
    "load_taxonomies",
]
