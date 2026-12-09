# Cyber and Data Security Architecture (v139 Zero-Trust)

## Threat Model
- API key or credential leakage
- Data exfiltration of signals, positions, or strategies
- Market data manipulation or anomalous regimes
- Strategy reverse engineering
- Supply-chain / dependency risks
- Insider or process-level privilege escalation

## Security Layers

### 1. Identity & Access
- No hard-coded secrets. Environment or encrypted vault only.
- Scoped, short-lived credentials (read-only for research).
- Principle of least privilege per module.
- Explicit key rotation guidance.

### 2. Data Protection
- Expanded redaction of secrets (additional API secret patterns, wallet formats, cloud/exchange tokens).
- HMAC-signed audit entries.
- Merkle tree integrity for the audit log.
- Improved differential privacy noise stubs with asset-class sensitivity scaling.
- Basic encryption stubs for sensitive fields.
- Stronger input validation (NaN, volume, range, extreme bar checks).

### 3. Runtime Protection
- Adaptive token-bucket rate limiting with tighter limits for high-volatility/meme classes.
- Multi-stat anomaly detection incorporating volume concentration, ATR, and indicator extremes.
- Refined circuit-breaker with adaptive exponential recovery.
- Strict input validation.

### 4. Monitoring & Response
- Immutable append-only audit log with hash chaining.
- Merkle root for integrity verification.
- Alerting stubs on rate-limit hits or circuit-breaker trips.

### 5. Secure Development
- Paper-only by default.
- CI includes basic secret scanning and unit tests.
- Dependency pinning recommended.

## Asset Class Considerations
- **Major / Large-alt**: Balanced multi-factor with multi-horizon, volume concentration, ATR adaptation.
- **Mid / Small / High-vol / Meme**: Higher oscillator weight, wider adaptive thresholds, volume/liquidity filters.
- **Stable**: Tighter thresholds, mean-reversion bias.
- **Perp**: Funding-aware proxies (stubs), moderate leverage awareness (paper only).
- **DeFi**: Liquidity, volume profile, OBV/CMF/Chaikin/Force/EMV weighting.

All strategies remain paper-only. No live execution path is implemented.
