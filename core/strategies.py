import pandas as pd

def ema(series, period): return series.ewm(span=period, adjust=False).mean()

def rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/period).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/period).mean()
    return 100 - 100 / (1 + gain / loss)

def _signal(df):
    """Retourne 'buy' | 'sell' | None sur la dernière bougie fermée."""
    last = df.iloc[-2]  # bougie clôturée
    prev = df.iloc[-3]
    if prev.ema_fast < prev.ema_slow and last.ema_fast > last.ema_slow \
       and last.rsi > 50:
        return "buy"
    if prev.ema_fast > prev.ema_slow and last.ema_fast < last.ema_slow \
       and last.rsi < 50:
        return "sell"
    return None

def swing_signal(df: pd.DataFrame):
    """Swing : EMA 20/50 sur H4, RSI 14 comme filtre."""
    df = df.copy()
    df["ema_fast"] = ema(df.close, 20)
    df["ema_slow"] = ema(df.close, 50)
    df["rsi"] = rsi(df.close)
    return _signal(df)

def scalping_signal(df: pd.DataFrame):
    """Scalping : EMA 9/21 sur M5, RSI 14, filtre volatilité (ATR)."""
    df = df.copy()
    df["ema_fast"] = ema(df.close, 9)
    df["ema_slow"] = ema(df.close, 21)
    df["rsi"] = rsi(df.close)
    atr = (df.high - df.low).rolling(14).mean()
    if atr.iloc[-2] < atr.rolling(50).mean().iloc[-2]:
        return None  # marché trop calme pour scalper
    return _signal(df)
