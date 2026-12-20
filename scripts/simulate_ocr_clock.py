"""Loopback-only ScoreSight clock simulator for safe local format testing.

Run with Python 3, then connect an isolated Field Scoreboard test instance to
http://127.0.0.1:18199. This never connects to or changes a real ScoreSight source.
Stop with Ctrl+C. Each reading is held for four seconds; the sequence repeats.
"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18199)
    parser.add_argument('--shot', action='store_true',
                        help='Replay the SHOT substitution with both clocks and no Period mapping.')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port must be between 1 and 65535')
    sequence = [(text, 'Success') for text in (
        '8:00', '08:00', '01:01', '1:00', '59.99', '59.98', '59.9',
        '30.65', '10.01', '10.00', '9.99', '9.85', '9.8', '9', '09.05', '9.04', '00.01', '00.00', '0', '10', '1:00', '8:00')]
    sequence += [('59.999', 'Success'), ('0.00', 'FailedFilter')]
    shot_sequence = [
        ('8:00', '30'), ('1:00', '24'), ('30.01', '30'), ('30.00', '30'),
        ('29.99', '5'), ('25', '14'), ('23.45', 'SHOT'), ('9.75', '1'),
        ('00.00', '0'), ('8:00', '30'),
    ]
    started = time.monotonic()

    class Source(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.path != '/json':
                self.send_error(404)
                return
            index = int((time.monotonic() - started) / 4)
            if args.shot:
                text, shot = shot_sequence[index % len(shot_sequence)]
                fields = [{'name': 'Time', 'text': text, 'state': 'Success'},
                          {'name': 'Shot Clock', 'text': shot, 'state': 'Success'}]
            else:
                text, state = sequence[index % len(sequence)]
                fields = [{'name': 'Time', 'text': text, 'state': state}]
            payload = json.dumps(fields).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    with ThreadingHTTPServer(('127.0.0.1', args.port), Source) as server:
        print(f'SIMULATED ScoreSight: http://127.0.0.1:{args.port}', flush=True)
        if args.shot:
            print('Follow Time and Shot Clock. Four seconds per pair, including false digits, SHOT, zero and an 8:00 reset. Ctrl+C stops.', flush=True)
        else:
            print('Four seconds per reading; includes hundredths, an 8:00 quarter reset and invalid/rejected readings. Ctrl+C stops.', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
