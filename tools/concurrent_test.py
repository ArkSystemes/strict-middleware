import threading
import time
import httpx

URL = "http://127.0.0.1:8000/process"

results = []

def call():
    with httpx.Client(timeout=10.0) as c:
        r = c.post(URL, json={"email": "user@example.com", "text": "hello"})
        results.append((r.status_code, r.text))

t1 = threading.Thread(target=call)
t2 = threading.Thread(target=call)

t1.start()
time.sleep(0.01)
t2.start()

t1.join()
t2.join()

print(results)
