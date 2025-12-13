#!/usr/bin/env python3
"""Start server.py as a subprocess, call get_time and print the JSON response."""
import subprocess, sys, json, time

PY = sys.executable

def main():
    p = subprocess.Popen([PY, 'server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    # handshake
    p.stdin.write(json.dumps({'id':1,'type':'handshake'}) + "\n")
    p.stdin.flush()
    _ = p.stdout.readline()
    # call get_time
    p.stdin.write(json.dumps({'id':2,'type':'call_tool','tool':'get_time','args':{}}) + "\n")
    p.stdin.flush()
    out = p.stdout.readline()
    print(out.strip())
    try:
        p.terminate()
    except Exception:
        pass

if __name__ == '__main__':
    main()
