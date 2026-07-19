import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

W = [0.4072, 1.1829, 3.1262, 15.4722, 7.2102, 0.5316, 1.0651, 0.0234, 1.616,
     0.1544, 1.0824, 1.9813, 0.0953, 0.2975, 2.2042, 0.2407, 2.9466, 0.5034, 0.6567]

RETENTION = 0.9
F = 19.0 / 81.0
DECAY = -0.5
AGAIN, HARD, GOOD, EASY = 1, 2, 3, 4


@dataclass
class State:
    stability: float
    difficulty: float
    reps: int
    lapses: int
    state: str
    due: datetime
    last: datetime | None


def retr(elapsed, s):
    if s <= 0:
        return 0.0
    return (1 + F * elapsed / s) ** DECAY


def d0(r):
    return min(max(W[4] - math.exp(W[5] * (r - 1)) + 1, 1.0), 10.0)


def s0(r):
    return max(W[r - 1], 0.1)


def next_d(d, r):
    nd = d - W[6] * (r - 3) * ((10 - d) / 9)
    nd = W[7] * d0(EASY) + (1 - W[7]) * nd
    return min(max(nd, 1.0), 10.0)


def rec_s(d, s, r, rating):
    hp = W[15] if rating == HARD else 1.0
    eb = W[16] if rating == EASY else 1.0
    return s * (1 + math.exp(W[8]) * (11 - d) * (s ** -W[9])
                * (math.exp(W[10] * (1 - r)) - 1) * hp * eb)


def forget_s(d, s, r):
    return W[11] * (d ** -W[12]) * (((s + 1) ** W[13]) - 1) * math.exp(W[14] * (1 - r))


def interval(s):
    return max(round((s / F) * (RETENTION ** (1 / DECAY) - 1)), 1)


def step(st, rating, when=None):
    when = when or datetime.now(timezone.utc)
    if st.state == "new":
        d, s, reps, lapses = d0(rating), s0(rating), 1, 0
    else:
        elapsed = max((when - st.last).total_seconds() / 86400.0, 0) if st.last else 0.0
        r = retr(elapsed, st.stability)
        d = next_d(st.difficulty, rating)
        if rating == AGAIN:
            s, lapses = forget_s(d, st.stability, r), st.lapses + 1
        else:
            s, lapses = rec_s(d, st.stability, r, rating), st.lapses
        reps = st.reps + 1
    days = 1 if rating == AGAIN else interval(s)
    return State(s, d, reps, lapses, "relearning" if rating == AGAIN else "review",
                 when + timedelta(days=days), when)
