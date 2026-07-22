from app.dashboard.repositories.dashboard import mask_phone


def test_mask_phone_keeps_only_last_two_digits() -> None:
    assert mask_phone("+79991234567") == "**********67"
    assert mask_phone(None) is None
