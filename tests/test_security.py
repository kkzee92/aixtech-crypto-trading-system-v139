from crypto_trading.security import redact_secrets, validate_input
from crypto_trading.data import generate_synthetic

def test_redact():
    text = "api_key=sk-abcdefghijklmnopqrstuvwxyz123456"
    redacted = redact_secrets(text)
    assert "sk-" not in redacted

def test_validate():
    df = generate_synthetic()
    assert validate_input(df)
