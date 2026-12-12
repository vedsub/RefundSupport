from datetime import date
from .db import get_conn

REFUND_WINDOW_DAYS = 14
MAX_PROGRESS_PERCENT = 20

def _err(message: str) -> dict:
  return {'status': 'error', 'error_message': message}
def _days_since(iso_date: str) -> int:
  return (date.today() - date.fromisoformat(iso_date)).days

def find_student_by_email(email: str) -> dict:
    """Finds a student by email address. Always the first step of any refund request.

    Args:
        email: The student's email address.
    """
    with get_conn() as c:
        row = c.execute(
            'SELECT student_id, name, email FROM students WHERE lower(email) = lower(?)',
            (email.strip(),),
        ).fetchone()
    if row is None:
        return _err(f'No student found with email {email}')
    return {'status': 'success', **dict(row)}
def list_student_enrollments(student_id: int) -> dict:
    '''Lists every course enrollment of a student, newest first.
    Args:
        student_id: The numeric student id returned by find_student_by_email.
    '''
    with get_conn() as c:
        rows = c.execute('''
            SELECT e.enrollment_id, co.title, e.enrolled_on, 
e.progress_percent,
                   e.amount_paid, e.status
            FROM enrollments e JOIN courses co ON co.course_id = e.course_id
            WHERE e.student_id = ? ORDER BY e.enrolled_on DESC''', 
(student_id,)).fetchall()
    if not rows:
        return _err(f'No enrollments for student {student_id}')
    return {'status': 'success', 'enrollments': [dict(r) for r in rows]}

def get_enrollment_details(enrollment_id: int) -> dict:
    '''Returns full details of one enrollment, including days since purchase.
    Args:
        enrollment_id: The numeric enrollment id.
22 / 170
'''
    with get_conn() as c:
      row = c.execute('''
        SELECT e.*, co.title FROM enrollments e
        JOIN courses co ON co.course_id = e.course_id
        WHERE e.enrollment_id = ?''', (enrollment_id,)).fetchone()
    if row is None:
      return _err(f'Enrollment {enrollment_id} not found')
    data = dict(row)
    data['days_since_purchase'] = _days_since(data['enrolled_on'])
    return {'status': 'success', **data}
  
# append to refund_agent/tools.py
def _evaluate(conn, enrollment_id: int):
    row = conn.execute(
        'SELECT * FROM enrollments WHERE enrollment_id = ?', (enrollment_id,)).fetchone()
    if row is None:
        return None
    days = _days_since(row['enrolled_on'])
    progress = row['progress_percent']
    status = row['status']
    reasons = []
    if status != 'active':
        reasons.append(f'enrollment status is {status}, not active')
    if days > REFUND_WINDOW_DAYS:
        reasons.append(f'purchased {days} days ago; the window is {REFUND_WINDOW_DAYS} days')
    if progress > MAX_PROGRESS_PERCENT:
        reasons.append(f'progress is {progress}%; the maximum is {MAX_PROGRESS_PERCENT}%')
    existing = conn.execute('''SELECT refund_id FROM refunds
        WHERE enrollment_id = ? AND status <> 'rejected' ''', (enrollment_id,)).fetchone()
    if existing:
        existing_id = existing['refund_id']
        reasons.append(f'refund {existing_id} already exists for this enrollment')
    return {'eligible': not reasons, 'reasons': reasons, 'refund_amount': row['amount_paid']}


def check_refund_eligibility(enrollment_id: int) -> dict:
    '''Checks whether an enrollment qualifies for a refund under the policy.
    Returns eligible (true or false), the reasons, and the refund amount.

    Args:
        enrollment_id: The numeric enrollment id to check.
    '''
    with get_conn() as c:
        verdict = _evaluate(c, enrollment_id)
    if verdict is None:
        return _err(f'Enrollment {enrollment_id} not found')
    return {'status': 'success', **verdict}