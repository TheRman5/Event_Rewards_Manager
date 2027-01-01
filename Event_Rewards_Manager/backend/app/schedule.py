"""Generate private, individualized randomized attendance check offsets.

Offsets are seconds relative to event start. Caller stores schedule on backend.
"""
import secrets


def generate_check_offsets(duration_seconds: int, count: int = 6, min_spacing_seconds: int = 120, rng=None) -> list[int]:
    """Return initial, random and final check times.

    Requires at least one sample slot at each boundary; random offsets are
    spaced by a configured minimum gap. Remaining slack is randomly distributed
    among the gaps. Caller must never reveal the offsets to attendees.
    """
    if count < 0 or count > 60:
        raise ValueError("count must be between 0 and 60")
    if min_spacing_seconds < 1:
        raise ValueError("min_spacing_seconds must be positive")
    start, end = 120, duration_seconds - 300
    if start >= end:
        raise ValueError("event must exceed seven minutes")
    if (count + 1) * min_spacing_seconds > end - start:
        raise ValueError("not enough room for the requested checks and spacing")
    if count == 0:
        return [start, end]
    rand = rng or secrets.SystemRandom()
    excess = (end - start) - (count + 1) * min_spacing_seconds
    # Partition slack into random gaps while retaining minimum separation.
    cuts = sorted([rand.randrange(excess + 1) for _ in range(count)]) if excess else [0] * count
    gaps = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, count)] + [excess - cuts[-1]]
    result = [start]
    t = start
    for gap in gaps[:-1]:
        t += min_spacing_seconds + gap
        result.append(t)
    result.append(end)
    return result
