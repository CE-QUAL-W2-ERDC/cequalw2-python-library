"""
CE-QUAL-W2 Statistical Comparison Module

This module provides statistical functions for comparing CE-QUAL-W2 model outputs,
including standard hydrological model performance metrics.

Author: Todd E. Steissberg, PhD, PE
    Research Environmental Engineer
    Lead, Environmental Modeling Team
    Water Quality and Contaminant Modeling Branch
    Environmental Laboratory
    U.S. Army Engineer Research and Development Center
    3909 Halls Ferry Road
    Vicksburg MS 39180-6199
"""

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from . import w2_io


@dataclass
class ComparisonMetrics:
    """Container for statistical comparison results between baseline and test data.

    Attributes:
        n_samples: Number of valid data points compared
        rmse: Root Mean Square Error
        nse: Nash-Sutcliffe Efficiency (1.0 = perfect, <0 = worse than mean)
        pbias: Percent Bias (positive = overestimate, negative = underestimate)
        r_squared: Coefficient of determination
        mae: Mean Absolute Error
        max_abs_error: Maximum absolute error
        nrmse: Normalized RMSE (RMSE / data range)
        kge: Kling-Gupta Efficiency (modern alternative to NSE)
    """

    n_samples: int
    rmse: float
    nse: float
    pbias: float
    r_squared: float
    mae: float
    max_abs_error: float
    nrmse: Optional[float] = None
    kge: Optional[float] = None

    def to_dict(self) -> dict:
        """Convert metrics to dictionary."""
        return {
            'n_samples': self.n_samples,
            'rmse': self.rmse,
            'nse': self.nse,
            'pbias': self.pbias,
            'r_squared': self.r_squared,
            'mae': self.mae,
            'max_abs_error': self.max_abs_error,
            'nrmse': self.nrmse,
            'kge': self.kge,
        }


def rmse(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Root Mean Square Error.

    RMSE = sqrt(mean((baseline - test)^2))

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Root mean square error (same units as input data)
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)
    return float(np.sqrt(np.mean((baseline - test) ** 2)))


def nse(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Nash-Sutcliffe Efficiency.

    NSE = 1 - sum((baseline - test)^2) / sum((baseline - mean(baseline))^2)

    NSE ranges from -infinity to 1:
    - NSE = 1: Perfect match
    - NSE = 0: Model is as good as using the mean of baseline
    - NSE < 0: Model is worse than using the mean

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Nash-Sutcliffe Efficiency coefficient
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)

    ss_res = np.sum((baseline - test) ** 2)
    ss_tot = np.sum((baseline - np.mean(baseline)) ** 2)

    if ss_tot == 0:
        return np.nan

    return float(1 - (ss_res / ss_tot))


def pbias(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Percent Bias.

    PBIAS = 100 * sum(test - baseline) / sum(baseline)

    PBIAS indicates systematic over/under prediction:
    - PBIAS > 0: Model overestimates
    - PBIAS < 0: Model underestimates
    - PBIAS = 0: No systematic bias

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Percent bias (%)
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)

    baseline_sum = np.sum(baseline)
    if baseline_sum == 0:
        return np.nan

    return float(100 * np.sum(test - baseline) / baseline_sum)


def r_squared(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Coefficient of Determination (R-squared).

    R^2 = correlation(baseline, test)^2

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Coefficient of determination (0 to 1)
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)

    if len(baseline) < 2:
        return np.nan

    r = np.corrcoef(baseline, test)[0, 1]
    if np.isnan(r):
        return np.nan

    return float(r ** 2)


def mae(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Mean Absolute Error.

    MAE = mean(|baseline - test|)

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Mean absolute error (same units as input data)
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)
    return float(np.mean(np.abs(baseline - test)))


def kge(baseline: np.ndarray, test: np.ndarray) -> float:
    """Calculate Kling-Gupta Efficiency.

    KGE = 1 - sqrt((r - 1)^2 + (alpha - 1)^2 + (beta - 1)^2)

    where:
    - r = correlation coefficient
    - alpha = std(test) / std(baseline)
    - beta = mean(test) / mean(baseline)

    KGE is a modern alternative to NSE that decomposes model performance
    into correlation, variability bias, and mean bias components.

    KGE ranges from -infinity to 1:
    - KGE = 1: Perfect match
    - KGE > -0.41: Model is better than using the mean (Knoben et al., 2019)

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        Kling-Gupta Efficiency coefficient
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)

    if len(baseline) < 2:
        return np.nan

    # Correlation
    r = np.corrcoef(baseline, test)[0, 1]
    if np.isnan(r):
        return np.nan

    # Variability ratio (alpha)
    std_baseline = np.std(baseline)
    if std_baseline == 0:
        return np.nan
    alpha = np.std(test) / std_baseline

    # Bias ratio (beta)
    mean_baseline = np.mean(baseline)
    if mean_baseline == 0:
        return np.nan
    beta = np.mean(test) / mean_baseline

    return float(1 - np.sqrt((r - 1) ** 2 + (alpha - 1) ** 2 + (beta - 1) ** 2))


def compare(baseline: np.ndarray, test: np.ndarray) -> ComparisonMetrics:
    """Calculate all comparison metrics between baseline and test arrays.

    This function computes a comprehensive set of statistical metrics
    for comparing model outputs against baseline/reference data.

    Args:
        baseline: Reference/baseline values
        test: Test/model values to compare

    Returns:
        ComparisonMetrics dataclass containing all computed metrics

    Raises:
        ValueError: If no valid (non-NaN) data points exist after filtering
    """
    baseline = np.asarray(baseline, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)

    # Remove NaN pairs
    mask = ~(np.isnan(baseline) | np.isnan(test))
    b = baseline[mask]
    t = test[mask]

    if len(b) == 0:
        raise ValueError("No valid (non-NaN) data points to compare")

    # Calculate RMSE for NRMSE calculation
    rmse_val = rmse(b, t)

    # Calculate NRMSE
    data_range = np.max(b) - np.min(b)
    nrmse_val = rmse_val / data_range if data_range > 0 else np.nan

    return ComparisonMetrics(
        n_samples=len(b),
        rmse=rmse_val,
        nse=nse(b, t),
        pbias=pbias(b, t),
        r_squared=r_squared(b, t),
        mae=mae(b, t),
        max_abs_error=float(np.max(np.abs(b - t))),
        nrmse=nrmse_val,
        kge=kge(b, t),
    )


def compare_dataframes(
    baseline_df: pd.DataFrame,
    test_df: pd.DataFrame,
    index_col: str = 'JDAY',
    additional_keys: list[str] | None = None,
) -> dict[str, ComparisonMetrics]:
    """Compare two DataFrames column by column after aligning on index.

    This function aligns two DataFrames on a common index column (typically JDAY),
    then computes comparison metrics for each matching column.

    For files with multiple rows per JDAY (e.g., mass balance files with a WB
    water body column), the WB column is automatically detected and included
    in the merge key to ensure correct row matching.

    Args:
        baseline_df: Reference/baseline DataFrame
        test_df: Test/model DataFrame to compare
        index_col: Name of the index column to align on (default: 'JDAY')
        additional_keys: Additional columns to use as merge keys (auto-detected if None)

    Returns:
        Dictionary mapping column names to their ComparisonMetrics

    Example:
        >>> baseline = pd.DataFrame({'JDAY': [1, 2, 3], 'T': [20, 21, 22]})
        >>> test = pd.DataFrame({'JDAY': [1, 2, 3], 'T': [20.1, 21.0, 22.1]})
        >>> results = compare_dataframes(baseline, test)
        >>> print(results['T'].rmse)
        0.0816...
    """
    # Reset index to make it a column for merging
    # Handle cases where index.name might be None or different from index_col
    baseline_reset = baseline_df.reset_index()
    test_reset = test_df.reset_index()

    # Rename the index column to index_col if it's named differently
    if 'index' in baseline_reset.columns:
        baseline_reset = baseline_reset.rename(columns={'index': index_col})
    if 'index' in test_reset.columns:
        test_reset = test_reset.rename(columns={'index': index_col})

    # Build the list of merge keys
    merge_keys = [index_col]

    # Auto-detect additional keys if not specified
    if additional_keys is None:
        # Check for WB (water body) column - common in mass balance and other files
        # that have multiple rows per JDAY
        if 'WB' in baseline_reset.columns and 'WB' in test_reset.columns:
            merge_keys.append('WB')
    else:
        merge_keys.extend(additional_keys)

    # Align on merge keys
    merged = pd.merge(
        baseline_reset,
        test_reset,
        on=merge_keys,
        suffixes=('_base', '_test'),
    )

    results = {}

    # Get columns from baseline (excluding merge key columns)
    baseline_cols = list(baseline_df.columns)
    skip_cols = set(merge_keys)

    for col in baseline_cols:
        if col in skip_cols:
            continue

        # Determine column names in merged DataFrame
        base_col = f"{col}_base" if f"{col}_base" in merged.columns else col
        test_col = f"{col}_test" if f"{col}_test" in merged.columns else col

        if base_col not in merged.columns or test_col not in merged.columns:
            continue

        try:
            results[col] = compare(
                merged[base_col].values,
                merged[test_col].values,
            )
        except ValueError:
            # Skip columns with no valid data
            continue

    return results
