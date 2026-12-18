"""E2/E3 与 G1：在班级授权后按同一截止时间读取各域的最少统计字段。"""

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from mvstudy.domains.experiments import class_run_statuses
from mvstudy.domains.platform import class_exists
from mvstudy.domains.submissions import submission_versions
from mvstudy.domains.teaching import experiment_recipients, submission_scores

from .metrics import SHANGHAI
from .models import LearningEvent


def load_snapshot(
    class_id: str, session: Session, start: datetime, end: datetime,
) -> dict[str, Any] | None:
    if not class_exists(session, class_id):
        return None

    as_of = datetime.now(SHANGHAI)
    cutoff = min(end, as_of)
    recipients = experiment_recipients(session, class_id, start, cutoff)
    submissions = submission_versions(session, {r["assignment_id"] for r in recipients}, cutoff)
    questions = select(LearningEvent.type, LearningEvent.topic).where(
        LearningEvent.class_id == class_id, LearningEvent.type == "question.answered",
        LearningEvent.occurred_at >= start, LearningEvent.occurred_at < cutoff,
    )
    return {
        "as_of": as_of,
        "recipients": recipients,
        "submissions": submissions,
        "runs": class_run_statuses(session, class_id, start, cutoff),
        "events": session.execute(questions).mappings().all(),
        "grades": submission_scores(session, {s["submission_id"] for s in submissions}),
    }
