"""Determinism + fraction-sanity tests for prahari.datagen.population.generate_accounts."""

import pandas as pd

from prahari.datagen.population import generate_accounts


def test_fraction_sanity() -> None:
    df = generate_accounts(1000, seed=42)

    normal = ((df["account_type"] == "INDIVIDUAL") & ~df["is_victim"]).mean()
    merchant = (df["account_type"] == "MERCHANT").mean()
    victim = df["is_victim"].mean()
    collector = (df["mule_role"] == "COLLECTOR").mean()
    layer = (df["mule_role"] == "LAYER").mean()
    cashout = (df["mule_role"] == "CASHOUT").mean()

    assert abs(normal - 0.82) < 0.05
    assert abs(merchant - 0.06) < 0.03
    assert abs(victim - 0.08) < 0.03
    assert abs(collector - 0.016) < 0.02
    assert abs(layer - 0.016) < 0.02
    assert abs(cashout - 0.008) < 0.02


def test_determinism() -> None:
    df1 = generate_accounts(500, seed=7)
    df2 = generate_accounts(500, seed=7)
    pd.testing.assert_frame_equal(df1, df2)


def test_display_name_shared_pool() -> None:
    df = generate_accounts(2000, seed=1)
    mule_names = set(df.loc[df["is_mule"], "display_name"])
    normal_names = set(df.loc[~df["is_mule"], "display_name"])
    assert mule_names & normal_names, "mule and non-mule names must be drawn from the same pool"
