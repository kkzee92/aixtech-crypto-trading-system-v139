# Trading Strategies (v139)

Multi-factor adaptive signals tailored per asset class.

## Core Indicators (proxies)
- RSI, MACD histogram, Bollinger %B
- Aroon Oscillator, Chaikin Oscillator
- Stochastic RSI, Ultimate Oscillator
- Force Index, TRIX, Ease of Movement (EMV)
- Multi-horizon EMAs (9/21/50)
- Volume concentration proxy
- ATR for volatility adaptation

## Asset-Class Adaptations
- **major**: Balanced weighting, standard thresholds.
- **high_vol / meme / small_alt**: Higher thresholds, stronger volume filters.
- **stable**: Lower thresholds, mean-reversion emphasis.
- **perp**: Moderate adjustments for funding awareness (stub).
- **defi**: Elevated liquidity and volume-based weights.

## Signal Generation
Composite score with adaptive threshold based on volatility, ATR, and volume concentration. Mandatory risk gates before any signal approval. Paper mode only.

## Risk Gates
- Position size and drawdown checks (stubs)
- Anomaly detection vetoes
- Circuit breakers on extreme scores or data quality failures
