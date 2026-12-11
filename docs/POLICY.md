# Refund Policy and Architecture
Eligible only if: status active, purchased <= 14 days ago, progress <= 20%, 
no existing refund.
Refund amount = amount paid. Refund starts as 'pending'.
Flow: user -> agent -> [find student -> list enrollments -> check eligibility
-> user confirms -> create refund -> report refund id] -> SQLite
Tools (6): find_student_by_email, list_student_enrollments, 
get_enrollment_details,
check_refund_eligibility, create_refund_request, get_refund_status
Principle: create_refund_request re-validates eligibility; the model cannot 
bypass policy.