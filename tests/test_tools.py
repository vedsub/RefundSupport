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