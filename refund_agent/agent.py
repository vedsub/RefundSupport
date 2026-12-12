# refund_agent/agent.py
from google.adk.agents import Agent
from .prompts import INSTRUCTION
from .tools import (find_student_by_email, list_student_enrollments,
                    get_enrollment_details, check_refund_eligibility,
                    create_refund_request, get_refund_status)

root_agent = Agent(
    name='refund_agent',
    model='gemini-2.5-flash',
    description='Handles course refund requests for CampusX Learning.',
    instruction=INSTRUCTION,
    generate_content_config={'temperature': 0.1},
    tools=[find_student_by_email, list_student_enrollments, get_enrollment_details,
           check_refund_eligibility, create_refund_request, get_refund_status],
)