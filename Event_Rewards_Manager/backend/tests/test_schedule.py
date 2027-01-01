import random
import pytest
from app.schedule import generate_check_offsets


def test_schedule_has_boundaries_and_spacing():
    times = generate_check_offsets(7200, count=6, rng=random.Random(2027))
    assert len(times) == 8
    assert times[0] == 120
    assert times[-1] == 6900
    assert all(b - a >= 120 for a, b in zip(times, times[1:]))


def test_schedules_differ():
    a = generate_check_offsets(7200, count=6, rng=random.Random(1))
    b = generate_check_offsets(7200, count=6, rng=random.Random(2))
    assert a != b


def test_impossible_configuration_rejected():
    with pytest.raises(ValueError):
        generate_check_offsets(900, count=6)


def test_no_random_checks():
    assert generate_check_offsets(900, count=0) == [120, 600]
