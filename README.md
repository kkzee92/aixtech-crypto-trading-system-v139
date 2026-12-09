# AIxTech Crypto Trading System v139

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class. Includes refined indicators (RSI, MACD, Bollinger %B, Aroon, Chaikin, Stochastic RSI, Ultimate Oscillator, Force Index, TRIX, EMV, multi-horizon EMA, volume concentration proxy), adaptive thresholds, advanced anomaly detection, and strengthened zero-trust cyber and data security architecture. Research and educational purposes only. Builds on v138 and zeekiankok92 harness patterns.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
v139 enhancements:

- Refined asset-class strategies with volume concentration proxy, improved adaptive multi-horizon weighting, stronger volume/liquidity filters, refined adaptive thresholds incorporating ATR, drawdown, and volume concentration
- Advanced risk gates and anomaly detection
- Strengthened zero-trust security: expanded secret redaction (including more API secret patterns), improved differential privacy sensitivity scaling, refined circuit-breaker adaptive timeouts, HMAC-signed Merkle audit logs
- Synthetic data mode by default
- CI-ready structure

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
