import pandas as pd
import pytest

from src.transform import clean, validate


def make_raw(**overrides):
    """One fake raw row, shaped like the API data. Override any field."""
    row = {
        "_id": 1,
        "month": "2024-01",
        "town": " bishan ",
        "flat_type": "4 room",
        "block": "123",
        "street_name": "BISHAN ST 12",
        "storey_range": "10 TO 12",
        "floor_area_sqm": "90",
        "flat_model": "Model A",
        "lease_commence_date": "1990",
        "remaining_lease": "65 years 04 months",
        "resale_price": "600000",
    }
    row.update(overrides)
    return pd.DataFrame([row])


def test_storey_range_is_split():
    df = clean(make_raw())
    assert df.loc[0, "storey_min"] == 10
    assert df.loc[0, "storey_max"] == 12


def test_remaining_lease_converted_to_months():
    df = clean(make_raw())
    assert df.loc[0, "remaining_lease_months"] == 65 * 12 + 4


def test_lease_with_no_months_part():
    df = clean(make_raw(remaining_lease="70 years"))
    assert df.loc[0, "remaining_lease_months"] == 840


def test_text_is_tidied():
    df = clean(make_raw())
    assert df.loc[0, "town"] == "BISHAN"
    assert df.loc[0, "flat_type"] == "4 ROOM"


def test_price_per_sqm():
    df = clean(make_raw())
    assert df.loc[0, "price_per_sqm"] == pytest.approx(6666.67)


def test_duplicates_removed():
    raw = pd.concat([make_raw(), make_raw(_id=2)], ignore_index=True)
    assert len(clean(raw)) == 1


def test_validate_rejects_silly_price():
    df = clean(make_raw(resale_price="10"))
    with pytest.raises(AssertionError):
        validate(df)

def test_month_real_date(): 
    df = clean(make_raw())
    assert df.loc[0, "month"].year == 2024

def test_validate_small_area(): 
    df = clean(make_raw(floor_area_sqm = "10")) 
    with pytest.raises(AssertionError, match = "Floor area"): 
        validate(df) 