import hashlib
import hmac
import json
from urllib.parse import parse_qsl

from fastapi import HTTPException, Request, status

from app.core.configs.settings import get_settings


def verified_telegram_user(init_data: str, bot_token: str) -> dict:
    values = dict(parse_qsl(init_data, keep_blank_values=True))
    provided_hash = values.pop("hash", None)
    if not provided_hash:
        raise ValueError("Telegram init data does not contain a hash")
    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated_hash, provided_hash):
        raise ValueError("Telegram init data signature is invalid")
    if "user" not in values:
        raise ValueError("Telegram init data does not contain a user")
    return json.loads(values["user"])


async def require_admin(request: Request) -> dict:
    try:
        user = verified_telegram_user(request.headers.get("X-Telegram-Init-Data", ""), get_settings().bot_token)
    except (ValueError, json.JSONDecodeError) as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Telegram session") from error
    if int(user["id"]) not in get_settings().admin_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Dashboard is restricted to admins")
    return user
