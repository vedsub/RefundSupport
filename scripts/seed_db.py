from datetime import date, timedelta
from refund_agent.db import get_conn, init_db

def ago(days: int) -> str:
  return (date.today() - timedelta(days=days)).isoformat()
def seed():
  
  init_db()
  with get_conn() as c:
    c.executemany('INSERT INTO students VALUES (?, ?, ?)', [
      (1, 'Asha Rao', 'asha@example.com'),
      (2, 'Ravi Kumar', 'ravi@example.com'),
      (3, 'Meera Iyer', 'meera@example.com'),
    ])
    c.executemany('INSERT INTO courses VALUES (?, ?, ?)', [
      (101, 'Python for Data Science', 4999),
      (102, 'Machine Learning Foundations', 7999),
      (103, 'Generative AI with ADK', 5999),
    ])
    c.executemany('INSERT INTO enrollments VALUES (?, ?, ?, ?, ?, ?, ?)', 
    [
      (1, 1, 101, ago(5), 10, 4999, 'active'),    
      (2, 1, 102, ago(40), 60, 7999, 'active'),
      (3, 2, 103, ago(10), 45, 5999, 'active'),  
      (4, 3, 102, ago(3), 5, 7999, 'active'),     

      (5, 2, 101, ago(20), 5, 4999, 'active'),    
])

if __name__ == '__main__':
  seed()
  print('Seeded.')