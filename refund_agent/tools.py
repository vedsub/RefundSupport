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
  
# append to refund_agent/tools.py
from datetime import datetime


def create_refund_request(enrollment_id: int, reason: str) -> dict:
    '''Creates a refund request for an eligible enrollment. Call this ONLY after
    check_refund_eligibility returned eligible=true AND the student confirmed.

    Args:
        enrollment_id: The numeric enrollment id to refund.
        reason: The student's stated reason for the refund.
    '''
    with get_conn() as c:
        verdict = _evaluate(c, enrollment_id)
        if verdict is None:
            return _err(f'Enrollment {enrollment_id} not found')
        if not verdict['eligible']:
            return _err('Not eligible: ' + '; '.join(verdict['reasons']))
        cur = c.execute(
            'INSERT INTO refunds (enrollment_id, reason, amount, status, requested_on) '
            'VALUES (?, ?, ?, ?, ?)',
            (enrollment_id, reason, verdict['refund_amount'], 'pending',
             datetime.now().isoformat(timespec='seconds')))
        c.execute('UPDATE enrollments SET status = ? WHERE enrollment_id = ?',
                  ('refund_pending', enrollment_id))
        refund_id = cur.lastrowid
    return {'status': 'success', 'refund_id': refund_id,
            'amount': verdict['refund_amount'], 'refund_status': 'pending'}


def get_refund_status(student_id: int) -> dict:
    '''Returns the status of all refund requests made by a student.

    Args:
        student_id: The numeric student id returned by find_student_by_email.
    '''
    with get_conn() as c:
        rows = c.execute('''
            SELECT r.refund_id, co.title, r.amount, r.status, r.requested_on
            FROM refunds r
            JOIN enrollments e ON e.enrollment_id = r.enrollment_id
            JOIN courses co ON co.course_id = e.course_id
            WHERE e.student_id = ? ORDER BY r.requested_on DESC''', (student_id,)).fetchall()
    if not rows:
        return _err('No refund requests found for this student')
    return {'status': 'success', 'refunds': [dict(r) for r in rows]}