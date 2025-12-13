"""Simple in-memory cache with optional disk persistence for learning.

This is a development helper that mimics basic Redis-like operations with TTL support.
"""
import time
from threading import Lock, Thread
from pathlib import Path
import json


class SimpleCache:
    def __init__(self, persist_file=None):
        self._data = {}
        self._lock = Lock()
        self._persist_file = Path(persist_file) if persist_file else None
        if self._persist_file and self._persist_file.exists():
            try:
                d = json.loads(self._persist_file.read_text(encoding='utf-8'))
                self._data = {k: (v['value'], v['exp']) for k, v in d.items()}
            except Exception:
                pass

    def set(self, key, value, ttl=None):
        exp = time.time() + ttl if ttl else None
        with self._lock:
            self._data[key] = (value, exp)
            self._maybe_persist()

    def get(self, key, default=None):
        with self._lock:
            pair = self._data.get(key)
            if not pair:
                return default
            val, exp = pair
            if exp and time.time() > exp:
                del self._data[key]
                self._maybe_persist()
                return default
            return val

    def delete(self, key):
        with self._lock:
            if key in self._data:
                del self._data[key]
                self._maybe_persist()

    def _maybe_persist(self):
        if not self._persist_file:
            return
        try:
            dump = {k: {'value': v[0], 'exp': v[1]} for k, v in self._data.items()}
            self._persist_file.write_text(json.dumps(dump), encoding='utf-8')
        except Exception:
            pass


cache = SimpleCache(persist_file='mcp_cache.json')

if __name__ == "__main__":
    cache.set('hello', 'world', ttl=60)
    print('saved hello -> world')
