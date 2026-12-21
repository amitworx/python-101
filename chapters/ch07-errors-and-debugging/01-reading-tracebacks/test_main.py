import traceback

import pytest
from main import average, class_report


def test_average():
    assert average([60, 80]) == 70


def test_empty_class_raises_zero_division():
    with pytest.raises(ZeroDivisionError) as info:
        class_report({"10-C": []})
    frames = [frame.name for frame in traceback.extract_tb(info.value.__traceback__)]
    assert frames[-2:] == ["class_report", "average"]
