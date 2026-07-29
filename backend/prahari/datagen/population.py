"""Synthetic account population generator — 04-DATA-SPEC.md §3.

Only account population. No topologies, no transactions, no label noise/injection — those are
H2-H6 scope (see .thekedar/tasks/002-datagen-skeleton.md).

Every column below is built as a full-length numpy/pandas array operation. No per-row Python
loop, no real bank/NPCI/UPI/government data (CLAUDE.md rule 1).
"""

from datetime import UTC, datetime

import numpy as np
import pandas as pd

# Deterministic anchor for "how long ago was this account opened" calculations. Never
# datetime.now() — the generator must reproduce byte-identical output for a given seed on
# any day it is run.
_REFERENCE_DATE = datetime(2026, 1, 1, tzinfo=UTC)

_PSP_CODES = [f"PSP_{i:02d}" for i in range(1, 13)]

# Generic synthetic first/last names — no resemblance to real government ID formats, no PII
# (CLAUDE.md rule 6).
_FIRST_NAMES = [
    "Aarav",
    "Vivaan",
    "Aditya",
    "Vihaan",
    "Arjun",
    "Reyansh",
    "Krishna",
    "Ishaan",
    "Rohan",
    "Karthik",
    "Saanvi",
    "Ananya",
    "Diya",
    "Aadhya",
    "Myra",
    "Kavya",
    "Ira",
    "Anika",
    "Riya",
    "Priya",
    "Neha",
    "Pooja",
    "Sanya",
    "Meera",
]
_LAST_NAMES = [
    "Sharma",
    "Verma",
    "Gupta",
    "Iyer",
    "Nair",
    "Reddy",
    "Rao",
    "Patel",
    "Singh",
    "Kumar",
    "Das",
    "Mukherjee",
    "Menon",
    "Pillai",
    "Joshi",
    "Bhat",
]
# Single shared pool for every account type. Mule display names must be drawn from the same
# pool as everyone else — never encode muleness into the name string (04-DATA-SPEC.md §3).
_NAME_POOL = np.array([f"{first} {last}" for first in _FIRST_NAMES for last in _LAST_NAMES])


def generate_accounts(
    n: int,
    seed: int,
    mule_fraction: float = 0.04,
    victim_fraction: float = 0.08,
    merchant_fraction: float = 0.06,
) -> pd.DataFrame:
    """Generate a synthetic account population per 04-DATA-SPEC.md §3.

    Six categories, as fractions of `n` (defaults shown):
      - INDIVIDUAL normal : 1 - mule_fraction - victim_fraction - merchant_fraction (~0.82)
      - MERCHANT legit    : merchant_fraction (~0.06)
      - INDIVIDUAL victim : victim_fraction (~0.08)
      - MULE collector    : 0.4 * mule_fraction (~0.016)
      - MULE layer        : 0.4 * mule_fraction (~0.016)
      - MULE cashout      : 0.2 * mule_fraction (~0.008)

    Seeded via `numpy.random.default_rng(seed)`: identical `n`/`seed` always yields a
    byte-for-byte identical DataFrame. Fully vectorised — no per-row Python loop.

    Returns a DataFrame with columns: account_id, account_type, mule_role, is_mule,
    is_victim, opened_at, kyc_level, display_name, psp.
    """
    if not 0.0 <= mule_fraction + victim_fraction + merchant_fraction <= 1.0:
        raise ValueError("mule_fraction + victim_fraction + merchant_fraction must be in [0, 1]")

    rng = np.random.default_rng(seed)

    normal_fraction = 1.0 - mule_fraction - victim_fraction - merchant_fraction
    category_fractions = {
        "individual_normal": normal_fraction,
        "merchant_legit": merchant_fraction,
        "individual_victim": victim_fraction,
        "mule_collector": 0.4 * mule_fraction,
        "mule_layer": 0.4 * mule_fraction,
        "mule_cashout": 0.2 * mule_fraction,
    }
    categories = list(category_fractions.keys())
    probs = np.array(list(category_fractions.values()))
    probs = probs / probs.sum()  # guard against floating-point drift before rng.choice

    category = rng.choice(categories, size=n, p=probs)

    is_mule = np.isin(category, ["mule_collector", "mule_layer", "mule_cashout"])
    is_victim = category == "individual_victim"
    is_merchant = category == "merchant_legit"
    is_layer = category == "mule_layer"

    account_type = np.select([is_mule, is_merchant], ["MULE", "MERCHANT"], default="INDIVIDUAL")
    mule_role = np.select(
        [category == "mule_collector", category == "mule_layer", category == "mule_cashout"],
        ["COLLECTOR", "LAYER", "CASHOUT"],
        default=None,
    )

    # --- opened_at ---
    # Non-mule accounts: uniform 1-8 years back. Mules: skewed to the last 120 days, but 30%
    # of mules are old accounts (same 1-8y window) so account age alone can't out a mule.
    days_back = rng.uniform(365.0, 365.0 * 8.0, size=n)
    mule_is_old = rng.random(size=n) < 0.30
    mule_recent_days_back = rng.uniform(0.0, 120.0, size=n)
    days_back = np.where(is_mule & ~mule_is_old, mule_recent_days_back, days_back)
    opened_at = pd.Timestamp(_REFERENCE_DATE) - pd.to_timedelta(days_back, unit="D")

    # --- kyc_level ---
    # Baseline FULL/MIN/NONE 85/12/3. Mules shifted toward MIN/NONE, but never exclusively.
    kyc_levels = np.array(["FULL", "MIN", "NONE"])
    kyc_baseline = rng.choice(kyc_levels, size=n, p=[0.85, 0.12, 0.03])
    kyc_mule = rng.choice(kyc_levels, size=n, p=[0.55, 0.30, 0.15])
    kyc_level = np.where(is_mule, kyc_mule, kyc_baseline)

    # --- display_name ---
    # Same shared pool for every account, mules included.
    display_name = rng.choice(_NAME_POOL, size=n)

    # --- psp ---
    # General population skews toward a handful of dominant PSPs (real-world app clustering).
    # Mule layer accounts draw uniformly across all 12, biasing them toward cross-PSP diversity.
    psp_codes = np.array(_PSP_CODES)
    dominant_weights = np.array([3, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], dtype=float)
    dominant_weights /= dominant_weights.sum()
    psp_general = rng.choice(psp_codes, size=n, p=dominant_weights)
    psp_uniform = rng.choice(psp_codes, size=n, p=np.full(12, 1.0 / 12.0))
    psp = np.where(is_layer, psp_uniform, psp_general)

    idx = np.arange(n)
    account_id = np.char.add(f"ACC_{seed:04d}_", np.char.zfill(idx.astype(str), 7))

    return pd.DataFrame(
        {
            "account_id": account_id,
            "account_type": account_type,
            "mule_role": mule_role,
            "is_mule": is_mule,
            "is_victim": is_victim,
            "opened_at": opened_at,
            "kyc_level": kyc_level,
            "display_name": display_name,
            "psp": psp,
        }
    )
