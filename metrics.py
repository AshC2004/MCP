"""Simple Prometheus-style metrics exposition (text format) using http.server.

Lightweight and dependency-free: exposes counters and gauges via `/metrics`.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time

_metrics = {"mcp_requests_total": 0}


def inc(name, amount=1):
    _metrics[name] = _metrics.get(name, 0) + amount


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/metrics':
            self.send_response(404)
            self.end_headers()
            return
        body = []
        for k, v in _metrics.items():
            body.append(f"{k} {v}")
        data = '\n'.join(body).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; version=0.0.4')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def start_metrics_server(port=9000):
    srv = HTTPServer(('0.0.0.0', port), MetricsHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


if __name__ == "__main__":
    s = start_metrics_server(9000)
    print('metrics server started at http://localhost:9000/metrics')
    try:
        while True:
            inc('mcp_requests_total')
            time.sleep(1)
    except KeyboardInterrupt:
        s.shutdown()
