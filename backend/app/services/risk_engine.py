import numpy as np
import pandas as pd


def calculate_daily_returns(price_records):

    if len(price_records) < 2:
        raise ValueError(
            "At least two historical prices are required."
        )

    # Extract closing prices
    data = [
        {
            "date": record.candle_time,
            "close": float(record.close)
        }
        for record in price_records
    ]

    df = pd.DataFrame(data)

    # Sort prices chronologically
    df = df.sort_values("date").reset_index(drop=True)

    # Validate closing prices
    prices = df["close"].to_numpy()

    if not np.isfinite(prices).all() or (prices <= 0).any():
        raise ValueError(
            "Invalid closing prices found in database."
        )

    # Calculate daily percentage returns
    df["daily_return"] = df["close"].pct_change()

    # Calculate cumulative returns
    df["cumulative_return"] = (
        (1 + df["daily_return"].fillna(0)).cumprod() - 1
    )

    results = []

    for row in df.itertuples():

        daily_return = (
            None
            if pd.isna(row.daily_return)
            else round(float(row.daily_return) * 100, 4)
        )

        cumulative_return = round(
            float(row.cumulative_return) * 100,
            4
        )

        results.append({
            "date": row.date.isoformat(),
            "close": round(float(row.close), 2),
            "daily_return_pct": daily_return,
            "cumulative_return_pct": cumulative_return
        })

    return results

def calculate_volatility_and_drawdown(price_records):

    if len(price_records) < 3:
        raise ValueError(
            "At least 3 historical prices are required."
        )

    data = [
        {
            "date": record.candle_time,
            "close": float(record.close)
        }
        for record in price_records
    ]

    df = pd.DataFrame(data)

    df = df.sort_values("date").reset_index(drop=True)

    prices = df["close"].to_numpy()

    if not np.isfinite(prices).all() or (prices <= 0).any():
        raise ValueError("Invalid closing prices found.")

    # Calculate daily returns
    daily_returns = df["close"].pct_change().dropna()

    # Annualized volatility using sample standard deviation
    daily_volatility = daily_returns.std(ddof=1)

    annualized_volatility = (
        daily_volatility * np.sqrt(252) * 100
    )

    # Calculate running peak
    df["running_peak"] = df["close"].cummax()

    # Calculate drawdown
    df["drawdown"] = (
        df["close"] / df["running_peak"]
    ) - 1

    # Identify maximum drawdown
    trough_index = df["drawdown"].idxmin()

    peak_index = (
        df.loc[:trough_index, "close"].idxmax()
    )

    max_drawdown = (
        df.loc[trough_index, "drawdown"] * 100
    )

    total_return = (
        (df["close"].iloc[-1] /
         df["close"].iloc[0]) - 1
    ) * 100

    return {
        "total_return_pct": round(float(total_return), 4),
        "daily_volatility_pct": round(
            float(daily_volatility * 100), 4
        ),
        "annualized_volatility_pct": round(
            float(annualized_volatility), 4
        ),
        "max_drawdown_pct": round(float(max_drawdown), 4),
        "drawdown_peak_date": (
            df.loc[peak_index, "date"].isoformat()
        ),
        "drawdown_trough_date": (
            df.loc[trough_index, "date"].isoformat()
        )
    }


def calculate_sharpe_and_var(
    price_records,
    annual_risk_free_rate=0.0,
    confidence_level=0.95
):

    if len(price_records) < 3:
        raise ValueError(
            "At least 3 historical prices are required."
        )

    if annual_risk_free_rate <= -1:
        raise ValueError("Invalid annual risk-free rate.")

    if not 0 < confidence_level < 1:
        raise ValueError("Invalid confidence level.")

    # Extract closing prices
    prices = np.array(
        [float(record.close) for record in price_records],
        dtype=float
    )

    if not np.isfinite(prices).all() or (prices <= 0).any():
        raise ValueError("Invalid closing prices found.")

    # Calculate daily returns
    daily_returns = np.diff(prices) / prices[:-1]

    # Calculate daily risk-free rate
    daily_risk_free_rate = (
        (1 + annual_risk_free_rate) ** (1 / 252)
    ) - 1

    # Calculate excess returns
    excess_returns = daily_returns - daily_risk_free_rate

    # Calculate annualized Sharpe ratio
    daily_std = np.std(excess_returns, ddof=1)

    if daily_std == 0:
        sharpe_ratio = None
    else:
        sharpe_ratio = (
            np.mean(excess_returns)
            / daily_std
            * np.sqrt(252)
        )

    # Calculate historical VaR
    var_threshold = np.quantile(
        daily_returns,
        1 - confidence_level,
        method="linear"
    )

    # Returns beyond the VaR threshold
    tail_returns = daily_returns[
        daily_returns <= var_threshold
    ]

    historical_var = max(
        0.0,
        -float(var_threshold) * 100
    )

    # Calculate Expected Shortfall
    expected_shortfall = max(
        0.0,
        -float(np.mean(tail_returns)) * 100
    )

    return {
        "sharpe_ratio": (
            round(float(sharpe_ratio), 4)
            if sharpe_ratio is not None
            else None
        ),

        "confidence_level_pct": confidence_level * 100,

        "historical_var_pct": round(
            historical_var, 4
        ),

        "expected_shortfall_pct": round(
            expected_shortfall, 4
        ),

        "observations": len(daily_returns),

        "tail_observations": len(tail_returns),

        "annual_risk_free_rate_pct": (
            annual_risk_free_rate * 100
        )
    }


def calculate_correlation_matrix(
    price_records_by_symbol: dict,
    min_observations: int = 10
) -> dict:
    """
    Calculate Pearson correlation between stock daily returns.

    Only dates available for every requested stock are considered.
    """

    price_series = {}

    # Step 1: Prepare closing-price series for each stock
    for symbol, records in price_records_by_symbol.items():

        rows = []

        for record in records:
            if record.close is None or record.candle_time is None:
                continue

            rows.append({
                "candle_time": record.candle_time,
                "close": float(record.close)
            })

        if not rows:
            continue

        df = pd.DataFrame(rows)

        df = df.drop_duplicates(
            subset=["candle_time"],
            keep="last"
        )

        df = df.sort_values("candle_time")

        df["close"] = pd.to_numeric(
            df["close"],
            errors="coerce"
        )

        df = df.dropna(subset=["close"])
        df = df[df["close"] > 0]

        price_series[symbol] = df.set_index(
            "candle_time"
        )["close"]

    # Step 2: Validate stock data
    if len(price_series) < 2:
        raise ValueError(
            "At least two stocks with valid price data are required."
        )

    # Step 3: Align dates across all stocks
    prices = pd.concat(
        price_series,
        axis=1,
        join="inner"
    ).dropna()

    if len(prices) < 2:
        raise ValueError(
            "Insufficient common dates across selected stocks."
        )

    # Step 4: Calculate daily percentage returns
    daily_returns = prices.pct_change(
        fill_method=None
    ).dropna(how="any")

    if len(daily_returns) < min_observations:
        raise ValueError(
            f"Only {len(daily_returns)} common return observations found. "
            f"Minimum required: {min_observations}."
        )

    # Step 5: Calculate Pearson correlation
    correlation = daily_returns.corr(
        method="pearson"
    )

    if correlation.isna().any().any():
        raise ValueError(
            "Correlation could not be calculated for one or more stocks."
        )

    # Step 6: Prepare API-friendly response
    symbols = list(correlation.columns)

    correlation_matrix = {
        row_symbol: {
            col_symbol: round(
                float(correlation.loc[row_symbol, col_symbol]),
                4
            )
            for col_symbol in symbols
        }
        for row_symbol in symbols
    }

    warning = None

    if len(daily_returns) < 30:
        warning = (
            "Limited historical observations. "
            "Correlation estimates may be unstable."
        )

    return {
        "symbols": symbols,
        "method": "Pearson",
        "price_observations": len(prices),
        "return_observations": len(daily_returns),
        "first_common_date": prices.index[0].isoformat(),
        "last_common_date": prices.index[-1].isoformat(),
        "correlation_matrix": correlation_matrix,
        "data_quality_warning": warning
    }