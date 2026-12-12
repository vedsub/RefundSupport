# run_sessions.py
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv('refund_agent/.env')
from refund_agent.agent import root_agent  # noqa: E402

APP, USER = 'refund_app', 'asha'


async def main():
    sessions = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name=APP, session_service=sessions)

    async def ask(session_id: str, text: str):
        print(f'\n[{session_id}] USER: {text}')
        msg = types.Content(role='user', parts=[types.Part(text=text)])
        async for ev in runner.run_async(user_id=USER, session_id=session_id, new_message=msg):
            if ev.is_final_response() and ev.content and ev.content.parts:
                print(f'[{session_id}] AGENT: {ev.content.parts[0].text}')

    await sessions.create_session(app_name=APP, user_id=USER, session_id='day1')
    await ask('day1', 'Refund please. asha@example.com, Python for Data Science, I changed my mind.')
    await ask('day1', 'Yes, I confirm.')

    await sessions.create_session(app_name=APP, user_id=USER, session_id='day2')   # fresh history
    await ask('day2', 'Hi, what is the status of my refund? My email is asha@example.com')

asyncio.run(main())