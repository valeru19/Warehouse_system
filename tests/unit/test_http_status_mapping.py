"""Перевод стабильных кодов ``ValueError`` из сервисов в HTTP-статусы."""

import pytest
from fastapi import HTTPException, status

from app.api.deps import http_exc_from_value_error, value_error_http_status

CONFLICT_CODES = [
    "username_taken",
    "email_taken",
    "category_name_exists",
    "already_shipped",
    "order_cancelled",
    "cancelled_shipment",
    "cannot_ship_in_current_status",
    "order_immutable_after_receive",
    "cannot_cancel_after_receipt",
    "cannot_cancel_shipment_status",
    "insufficient_stock",
]


@pytest.mark.parametrize("code", CONFLICT_CODES)
def test_business_conflicts_map_to_409(code: str) -> None:
    assert value_error_http_status(code) == status.HTTP_409_CONFLICT


def test_invalid_credentials_maps_to_401() -> None:
    assert value_error_http_status("invalid_credentials") == status.HTTP_401_UNAUTHORIZED


def test_inactive_user_maps_to_403() -> None:
    assert value_error_http_status("inactive") == status.HTTP_403_FORBIDDEN


@pytest.mark.parametrize("code", ["use_ship_endpoint", "recipient_only_when_editable", "???", ""])
def test_unknown_codes_fall_back_to_400(code: str) -> None:
    assert value_error_http_status(code) == status.HTTP_400_BAD_REQUEST


def test_http_exception_carries_status_and_original_message() -> None:
    exc = http_exc_from_value_error(ValueError("username_taken"))

    assert isinstance(exc, HTTPException)
    assert exc.status_code == status.HTTP_409_CONFLICT
    assert "username_taken" in str(exc.detail)
