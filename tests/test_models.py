from datetime import datetime, timezone

from app.models import Board, Group, List, Member, User, utcnow
from app.schemas.task import TaskCreate, TaskUpdate


def test_timestamp_defaults_are_naive():
    assert utcnow().tzinfo is None

    defaults = (
        User.__table__.c.created_at.default,
        Group.__table__.c.created_at.default,
        Member.__table__.c.joined_at.default,
        Board.__table__.c.created_at.default,
        List.__table__.c.created_at.default,
    )
    assert all(column.arg(None).tzinfo is None for column in defaults)


def test_task_dates_are_normalized():
    moment = datetime(2026, 1, 1, tzinfo=timezone.utc)

    task = TaskCreate(
        title="Task title",
        description="Description",
        list_id=1,
        due_date=moment,
    )
    assert task.due_date.tzinfo is None

    update = TaskUpdate(completed_at=moment)
    assert update.completed_at.tzinfo is None
