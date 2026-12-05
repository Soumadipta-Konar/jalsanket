"""
Unit test: Zero Data Leakage Verification.
Proves that features at time t depend strictly and exclusively on data up to time t,
with zero influence from future rainfall or future river discharge.
"""

import random
import numpy as np
import pandas as pd
import pytest
from ml.features import build_features_df, extract_features_at_date, FEATURE_COLUMNS


@pytest.fixture
def sample_dataset():
    """Generates synthetic multi-year daily hydrometeorological dataset."""
    dates = pd.date_range("2010-01-01", "2024-12-31", freq="D")
    n = len(dates)
    np.random.seed(42)
    # Seasonal synthetic discharge and rainfall
    doy = dates.dayofyear.values
    q = 100 + 50 * np.sin(2 * np.pi * doy / 365.25) + np.random.exponential(scale=20, size=n)
    p = np.maximum(0, 10 * np.sin(2 * np.pi * doy / 365.25) + np.random.normal(0, 5, size=n))
    
    df = pd.DataFrame({
        "date": dates,
        "river_discharge": q,
        "precipitation_sum": p
    })
    return df


def test_no_future_leakage_for_random_t(sample_dataset):
    """
    Test that for 10 randomly chosen timestamps t:
    1. Features at t calculated on the full dataset
    2. Features at t calculated on dataset strictly truncated at t
    are 100% mathematically identical across all feature columns.
    """
    df = sample_dataset.copy()
    full_feat = build_features_df(df, include_targets=True)
    
    # Pick 10 random indices between day 30 and day n-10
    valid_indices = range(30, len(df) - 10)
    random.seed(1337)
    sampled_indices = random.sample(valid_indices, 10)
    
    for idx in sampled_indices:
        t_date = df.iloc[idx]["date"]
        
        # Truncate dataset strictly at t (no future rows exist)
        truncated_df = df[df["date"] <= t_date].copy()
        trunc_feat = build_features_df(truncated_df, include_targets=False)
        
        # Row t from full calculation
        row_full = full_feat[full_feat["date"] == t_date][FEATURE_COLUMNS].iloc[0]
        # Row t from truncated calculation
        row_trunc = trunc_feat[trunc_feat["date"] == t_date][FEATURE_COLUMNS].iloc[0]
        
        # Check all features match to within machine precision
        for col in FEATURE_COLUMNS:
            v_full = row_full[col]
            v_trunc = row_trunc[col]
            assert np.isclose(v_full, v_trunc, rtol=1e-9, atol=1e-9), (
                f"Leakage detected on {t_date} for feature '{col}': full={v_full}, trunc={v_trunc}"
            )


def test_future_perturbation_invariance(sample_dataset):
    """
    Tests that corrupting/altering future rainfall and discharge at t+1, t+2, ...
    has absolutely zero impact on features at time t.
    """
    df_clean = sample_dataset.copy()
    t_idx = 500
    t_date = df_clean.iloc[t_idx]["date"]
    
    feat_clean = build_features_df(df_clean)
    val_clean = feat_clean[feat_clean["date"] == t_date][FEATURE_COLUMNS].iloc[0]
    
    # Create corrupted future dataframe
    df_corrupted = df_clean.copy()
    # Inject massive flood and hurricane rainfall in the future (t+1 onwards)
    df_corrupted.loc[t_idx + 1:, "river_discharge"] = 999999.0
    df_corrupted.loc[t_idx + 1:, "precipitation_sum"] = 88888.0
    
    feat_corrupted = build_features_df(df_corrupted)
    val_corrupted = feat_corrupted[feat_corrupted["date"] == t_date][FEATURE_COLUMNS].iloc[0]
    
    # Every feature at time t must remain invariant
    for col in FEATURE_COLUMNS:
        assert np.isclose(val_clean[col], val_corrupted[col], rtol=1e-9, atol=1e-9), (
            f"Feature '{col}' changed when future data was modified! Full leakage!"
        )


def test_extract_features_at_date(sample_dataset):
    """Tests the inference helper extract_features_at_date."""
    t_date = pd.Timestamp("2020-07-15")
    feat_row = extract_features_at_date(sample_dataset, t_date)
    assert len(feat_row) == 1
    assert list(feat_row.columns) == FEATURE_COLUMNS
    assert not feat_row.isna().any().any()


def test_walk_forward_and_loyo_fold_boundaries(sample_dataset):
    """Verifies Rule 4 Walk-Forward strict causality and LOYO +-14d edge buffer exclusion."""
    from ml.config import LOYO_BUFFER_DAYS
    from ml.train import get_loyo_fold, get_walk_forward_fold

    feat_df = build_features_df(sample_dataset, include_targets=True)
    # 1. Walk-forward 2018: every train date must strictly precede test year 2018-01-01
    wf_train, wf_test, _ = get_walk_forward_fold(feat_df, test_year=2018)
    assert not wf_train.empty and not wf_test.empty
    assert wf_train["date"].max() < pd.Timestamp("2018-01-01")
    assert wf_test["date"].dt.year.eq(2018).all()

    # 2. LOYO 2018: +-14d buffer around held-out year boundaries excluded from training
    loyo_train, loyo_test = get_loyo_fold(feat_df, test_year=2018)
    assert loyo_test["date"].dt.year.eq(2018).all()
    assert not loyo_train["date"].dt.year.eq(2018).any()
    min_test = loyo_test["date"].min()
    max_test = loyo_test["date"].max()
    before_train = loyo_train[loyo_train["date"] < min_test]
    after_train = loyo_train[loyo_train["date"] > max_test]
    assert (min_test - before_train["date"].max()).days >= LOYO_BUFFER_DAYS
    assert (after_train["date"].min() - max_test).days >= LOYO_BUFFER_DAYS
