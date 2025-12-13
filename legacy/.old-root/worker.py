"""Simple background worker using multiprocessing.Queue for demo and testing.

This is a lightweight replacement for learning; in production use Celery / RQ.
"""
from multiprocessing import Process, Queue
import time


def worker_loop(q: Queue):
    while True:
        item = q.get()
        if item is None:
            break
        func, args = item
        try:
            func(*args)
        except Exception as e:
            print('worker error', e)


def start_worker():
    q = Queue()
    p = Process(target=worker_loop, args=(q,), daemon=True)
    p.start()
    return p, q


def stop_worker(p: Process, q: Queue):
    q.put(None)
    p.join(timeout=5)


if __name__ == "__main__":
    p, q = start_worker()

    def say(msg):
        print('background:', msg)

    q.put((say, ('hello from bg',)))
    time.sleep(0.5)
    stop_worker(p, q)
