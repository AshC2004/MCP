import unittest
import subprocess
import sys
import json
import time

PY = sys.executable

class ContractTest(unittest.TestCase):
    def start_server(self):
        p = subprocess.Popen([PY, 'server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return p

    def read_json_line(self, proc, timeout=1.0):
        # simplistic read with timeout
        start = time.time()
        while True:
            line = proc.stdout.readline()
            if line:
                return json.loads(line)
            if time.time() - start > timeout:
                raise RuntimeError('timeout reading server stdout')

    def test_handshake(self):
        p = self.start_server()
        try:
            p.stdin.write(json.dumps({'id': 1, 'type': 'handshake'}) + "\n")
            p.stdin.flush()
            resp = self.read_json_line(p)
            self.assertEqual(resp.get('type'), 'handshake_ack')
        finally:
            try:
                p.stdin.close()
            except Exception:
                pass
            p.terminate()

    def test_call_tool_get_time(self):
        p = self.start_server()
        try:
            p.stdin.write(json.dumps({'id': 2, 'type': 'handshake'}) + "\n")
            p.stdin.flush()
            _ = self.read_json_line(p)
            # call get_time
            p.stdin.write(json.dumps({'id':3, 'type':'call_tool','tool':'get_time','args':{}}) + "\n")
            p.stdin.flush()
            resp = self.read_json_line(p)
            self.assertEqual(resp.get('type'), 'result')
            self.assertIn('result', resp)
        finally:
            try:
                p.stdin.close()
            except Exception:
                pass
            p.terminate()

if __name__ == '__main__':
    unittest.main()
