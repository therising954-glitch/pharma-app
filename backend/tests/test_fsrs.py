from datetime import datetime, timezone

from app.fsrs import step, State, AGAIN, GOOD, EASY


def fresh():
    return State(0, 0, 0, 0, "new", datetime.now(timezone.utc), None)


def test_good_schedules_future():
    st = step(fresh(), GOOD)
    assert st.state == "review"
    assert st.stability > 0
    assert st.due > datetime.now(timezone.utc)


def test_again_relearns():
    st = step(step(fresh(), GOOD), AGAIN)
    assert st.state == "relearning"
    assert st.lapses == 1


def test_easy_beats_good():
    assert step(fresh(), EASY).due >= step(fresh(), GOOD).due
