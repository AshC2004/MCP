import socket
import json
import time
import subprocess
import sys
import unittest

PY = sys.executable


class AsyncServerTest(unittest.TestCase):
    def start_server(self, retries=40, delay=0.05):
        p = subprocess.Popen([PY, 'async_server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        # wait until port is accepting connections
        for _ in range(retries):
            try:
                s = socket.create_connection(('127.0.0.1', 9000), timeout=0.2)
                s.close()
                return p
            except Exception:
                time.sleep(delay)
        p.terminate()
        raise RuntimeError('async_server failed to start')

    def test_handshake_and_call(self):
        p = self.start_server()
        try:
            s = socket.create_connection(('127.0.0.1', 9000), timeout=2)
            f = s.makefile(mode='rw')
            f.write(json.dumps({'id': 1, 'type': 'handshake'}) + '\n')
            f.flush()
            line = f.readline()
            obj = json.loads(line)
            self.assertEqual(obj.get('type'), 'handshake_ack')

            f.write(json.dumps({'id': 2, 'type': 'call_tool', 'tool': 'get_time', 'args': {}}) + '\n')
            f.flush()
            line = f.readline()
            obj = json.loads(line)
            self.assertEqual(obj.get('type'), 'result')
            self.assertIn('result', obj)
            f.close()
            s.close()
        finally:
            try:
                p.terminate()
            except Exception:
                pass


if __name__ == '__main__':
    unittest.main()
