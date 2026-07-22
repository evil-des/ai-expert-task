import hashlib
import hmac
from urllib.parse import urlencode

from app.core.security.telegram import verified_telegram_user


def test_telegram_init_data_signature_is_verified() -> None:
    token = "123:token"
    values = {"auth_date": "1", "query_id": "q", "user": '{"id":42,"first_name":"Admin"}'}
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    init_data = urlencode({**values, "hash": hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()})

    assert verified_telegram_user(init_data, token)["id"] == 42
