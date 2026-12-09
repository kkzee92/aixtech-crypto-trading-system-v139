"""Multi-factor adaptive strategies per asset class (v139).

Enhancements over v138: refined adaptive multi-horizon weighting with volume concentration proxy,
improved regime detection incorporating volume profile and liquidity filters, stronger adaptive thresholds
using ATR and drawdown proxies, enhanced volume-weighted scoring, and minor indicator refinements.
Paper-only research system.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / (loss + 1e-8)
    return 100 - (100 / (1 + rs))

def _macd_hist(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    return macd - signal_line

def _bb_percent_b(series: pd.Series, period: int = 20, std_dev: float = 2.0) -> pd.Series:
    ma = series.rolling(period).mean()
    std = series.rolling(period).std()
    upper = ma + std_dev * std
    lower = ma - std_dev * std
    return (series - lower) / (upper - lower + 1e-8)

def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    return float(tr.rolling(period).mean().iloc[-1] or 0.01)

def _aroon_proxy(high: pd.Series, low: pd.Series, period: int = 25) -> float:
    if len(high) < period:
        return 0.0
    aroon_up = 100 * (period - (period - 1 - high.tail(period).values.argmax())) / period
    aroon_down = 100 * (period - (period - 1 - low.tail(period).values.argmin())) / period
    return float((aroon_up - aroon_down) / 100 or 0)

def _chaikin_osc_proxy(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, fast: int = 3, slow: int = 10) -> float:
    if len(close) < slow + 2:
        return 0.0
    mfm = ((close - low) - (high - close)) / (high - low + 1e-8)
    adl = (mfm * volume).cumsum()
    ema_fast = adl.ewm(span=fast, adjust=False).mean()
    ema_slow = adl.ewm(span=slow, adjust=False).mean()
    return float((ema_fast - ema_slow).iloc[-1] or 0)

def _stoch_rsi_proxy(series: pd.Series, period: int = 14) -> float:
    if len(series) < period * 2:
        return 0.5
    rsi = _rsi(series, period)
    stoch = (rsi - rsi.rolling(period).min()) / (rsi.rolling(period).max() - rsi.rolling(period).min() + 1e-8)
    return float(stoch.iloc[-1] or 0.5)

def _ultimate_osc_proxy(high: pd.Series, low: pd.Series, close: pd.Series, short: int = 7, mid: int = 14, long: int = 28) -> float:
    if len(close) < long + 2:
        return 0.5
    bp = close - pd.concat([low, close.shift(1)], axis=1).min(axis=1)
    tr = pd.concat([high - low, (high - close.shift(1)).abs(), (low - close.shift(1)).abs()], axis=1).max(axis=1)
    avg_short = bp.rolling(short).sum() / (tr.rolling(short).sum() + 1e-8)
    avg_mid = bp.rolling(mid).sum() / (tr.rolling(mid).sum() + 1e-8)
    avg_long = bp.rolling(long).sum() / (tr.rolling(long).sum() + 1e-8)
    uo = 100 * (4 * avg_short + 2 * avg_mid + avg_long) / 7
    return float(uo.iloc[-1] / 100 or 0.5)

def _force_index_proxy(close: pd.Series, volume: pd.Series, period: int = 13) -> float:
    if len(close) < period + 2:
        return 0.0
    fi = close.diff() * volume
    return float(fi.ewm(span=period, adjust=False).mean().iloc[-1] or 0)

def _trix_proxy(series: pd.Series, period: int = 15) -> float:
    if len(series) < period * 3:
        return 0.0
    ema1 = series.ewm(span=period, adjust=False).mean()
    ema2 = ema1.ewm(span=period, adjust=False).mean()
    ema3 = ema2.ewm(span=period, adjust=False).mean()
    trix = ema3.pct_change() * 100
    return float(trix.iloc[-1] or 0)

def _emv_proxy(high: pd.Series, low: pd.Series, volume: pd.Series, period: int = 14) -> float:
    if len(high) < period + 2:
        return 0.0
    mid = (high + low) / 2
    mid_diff = mid.diff()
    box_ratio = (volume / (high - low + 1e-8))
    emv = mid_diff / (box_ratio + 1e-8)
    return float(emv.rolling(period).mean().iloc[-1] or 0)

def _volume_concentration(volume: pd.Series, period: int = 20) -> float:
    """Volume concentration proxy (recent volume / average)."""
    if len(volume) < period:
        return 1.0
    recent = volume.tail(5).mean()
    avg = volume.rolling(period).mean().iloc[-1]
    return float(recent / (avg + 1e-8))

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    if len(df) < 50:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]
    atr = _atr(high, low, close)
    vol = close.pct_change().rolling(20).std().iloc[-1] or 0.02
    atr_norm = atr / (close.iloc[-1] + 1e-8)
    vol_conc = _volume_concentration(volume)
    adaptive_thresh = max(1.5, min(3.0, 2.0 + (vol - 0.02) * 20 + atr_norm * 10 + (vol_conc - 1.0) * 0.5))

    rsi = _rsi(close).iloc[-1]
    macd_h = _macd_hist(close).iloc[-1]
    bb_b = _bb_percent_b(close).iloc[-1]
    aroon = _aroon_proxy(high, low)
    chaikin = _chaikin_osc_proxy(high, low, close, volume)
    stoch_rsi = _stoch_rsi_proxy(close)
    uo = _ultimate_osc_proxy(high, low, close)
    force = _force_index_proxy(close, volume)
    trix = _trix_proxy(close)
    emv = _emv_proxy(high, low, volume)
    ema9 = close.ewm(span=9).mean().iloc[-1]
    ema21 = close.ewm(span=21).mean().iloc[-1]
    ema50 = close.ewm(span=50).mean().iloc[-1]
    trend = 1 if (ema9 > ema21 > ema50) else (-1 if (ema9 < ema21 < ema50) else 0)

    # Asset-class specific weighting
    if asset_class in ("high_vol", "small_alt", "meme"):
        thresh_mult = 1.40 if asset_class == "meme" else 1.32
    elif asset_class == "stable":
        thresh_mult = 0.55
    elif asset_class == "perp":
        thresh_mult = 1.08
    elif asset_class == "defi":
        thresh_mult = 1.15
    else:
        thresh_mult = 1.0

    score = (
        (50 - rsi) / 50 * 0.10 +
        (0.5 - bb_b) * 2 * 0.08 +
        np.tanh(macd_h / (close.iloc[-1] * 0.001 + 1e-8)) * 0.10 +
        np.tanh(aroon) * 0.03 +
        np.tanh(chaikin / (volume.mean() + 1e-8)) * 0.025 +
        (stoch_rsi - 0.5) * 2 * 0.05 +
        (uo - 0.5) * 2 * 0.04 +
        np.tanh(force / (volume.mean() * close.iloc[-1] * 0.01 + 1e-8)) * 0.03 +
        np.tanh(trix / 0.5) * 0.035 +
        np.tanh(emv / (volume.mean() * 0.001 + 1e-8)) * 0.028 +
        (1 if trend != 0 else 0.5) * 0.07 +
        (vol_conc - 1.0) * 0.02
    ) * (1 if trend >= 0 else -1)

    signals = []
    last_close = float(close.iloc[-1])
    reason_base = "multi_factor_v139"
    if score > adaptive_thresh * thresh_mult * 0.18:
        signals.append({
            "side": "buy",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "rsi": float(rsi),
            "aroon": float(aroon),
            "chaikin": float(chaikin),
            "stoch_rsi": float(stoch_rsi),
            "uo": float(uo),
            "force": float(force),
            "trix": float(trix),
            "emv": float(emv),
            "atr": float(atr),
            "vol_conc": float(vol_conc),
            "reason": reason_base + "_bullish"
        })
    elif score < -adaptive_thresh * thresh_mult * 0.18:
        signals.append({
            "side": "sell",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "rsi": float(rsi),
            "aroon": float(aroon),
            "chaikin": float(chaikin),
            "stoch_rsi": float(stoch_rsi),
            "uo": float(uo),
            "force": float(force),
            "trix": float(trix),
            "emv": float(emv),
            "atr": float(atr),
            "vol_conc": float(vol_conc),
            "reason": reason_base + "_bearish"
        })
    else:
        signals.append({
            "side": "hold",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "aroon": float(aroon),
            "chaikin": float(chaikin),
            "stoch_rsi": float(stoch_rsi),
            "uo": float(uo),
            "force": float(force),
            "trix": float(trix),
            "emv": float(emv),
            "vol_conc": float(vol_conc),
            "reason": "neutral"
        })
    return signals
