"""All tunable constants, overridable via environment variable of the same name.

Non-negotiable per CLAUDE.md: magic numbers live here, nowhere else.
See 02-TRD.md §10 for the source list.
"""

import os

SCORE_WEIGHT_MODEL: float = float(os.getenv("SCORE_WEIGHT_MODEL", "0.65"))
SCORE_WEIGHT_RULES: float = float(os.getenv("SCORE_WEIGHT_RULES", "0.35"))
BAND_CAUTION_THRESHOLD: int = int(os.getenv("BAND_CAUTION_THRESHOLD", "40"))
BAND_BLOCK_THRESHOLD: int = int(os.getenv("BAND_BLOCK_THRESHOLD", "75"))
NAME_MATCH_SEVERE: float = float(os.getenv("NAME_MATCH_SEVERE", "0.40"))
NAME_MATCH_WARN: float = float(os.getenv("NAME_MATCH_WARN", "0.70"))
MAX_SUBGRAPH_NODES: int = int(os.getenv("MAX_SUBGRAPH_NODES", "300"))
EGO_NETWORK_HOPS: int = int(os.getenv("EGO_NETWORK_HOPS", "2"))
MODEL_VERSION: str = os.getenv("MODEL_VERSION", "prahari-lgbm-v1")

DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///artifacts/dataset.db")
