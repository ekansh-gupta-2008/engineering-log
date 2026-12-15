from datetime import date
import pytest
from seasons import calculate_minutes, format_minutes


def test_calculate_minutes():
    assert calculate_minutes(date(2025, 12, 15), date(2026, 12, 15)) == 525600
    assert calculate_minutes(date(2024, 12, 15), date(2026, 12, 15)) == 1051200
    # Leap year check (2024 has 366 days)
    assert calculate_minutes(date(2023, 12, 15), date(2024, 12, 15)) == 527040


def test_future_date():
    with pytest.raises(SystemExit):
        calculate_minutes(date(2027, 1, 1), date(2026, 12, 15))


def test_format_minutes():
    assert format_minutes(525600) == "Five hundred twenty-five thousand, six hundred minutes"
    assert format_minutes(1051200) == "One million, fifty-one thousand, two hundred minutes"
