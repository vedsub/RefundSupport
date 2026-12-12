from refund_agent.tools import (find_student_by_email,
list_student_enrollments,get_enrollment_details)
def test_find_student_case_insensitive():
  assert find_student_by_email('ASHA@example.com')['student_id'] == 1
def test_unknown_student():
  assert find_student_by_email('nobody@example.com')['status'] == 'error'
def test_list_enrollments():
  assert len(list_student_enrollments(1)['enrollments']) == 2
def test_details_has_days():
  assert get_enrollment_details(1)['days_since_purchase'] == 5
  
# append to tests/test_tools.py
from refund_agent.tools import check_refund_eligibility


def test_eligible():
    assert check_refund_eligibility(1)['eligible'] is True


def test_ineligible_gives_two_reasons():
    result = check_refund_eligibility(2)
    assert result['eligible'] is False and len(result['reasons']) == 2


def test_window_only():
    assert len(check_refund_eligibility(5)['reasons']) == 1
    
# append to tests/test_tools.py
from refund_agent.tools import create_refund_request, get_refund_status


def test_create_refund_and_status():
    created = create_refund_request(1, 'Changed my mind')
    assert created['status'] == 'success' and created['amount'] == 4999
    assert get_refund_status(1)['refunds'][0]['status'] == 'pending'


def test_cannot_refund_twice():
    create_refund_request(1, 'x')
    assert create_refund_request(1, 'x')['status'] == 'error'


def test_cannot_bypass_policy():
    assert create_refund_request(2, 'please')['status'] == 'error'