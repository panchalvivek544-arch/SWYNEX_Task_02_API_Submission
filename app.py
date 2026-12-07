"""SWYNEX Task 02 REST API implemented with Python standard library."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from database import connect, initialize_database

BASE = Path(__file__).resolve().parent
DB_PATH = os.environ.get('APP_DB', str(BASE / 'applications.db'))
CSV_PATH = os.environ.get('APP_CSV', str(BASE / 'data' / 'practice-data.csv'))
ALLOWED_ROLES = {'owner', 'agent', 'requester'}
ALLOWED_STATUSES = {'pending', 'open', 'closed'}
ALLOWED_REVIEWERS = {'recruiter', 'viewer'}
FIELDS = ['application_id', 'role', 'status', 'submitted_date', 'reviewer_role']

class APIHandler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body_json(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            raw = self.rfile.read(length) if length else b''
            value = json.loads(raw.decode('utf-8')) if raw else None
            return value, None
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            return None, 'Request body must contain valid JSON.'

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/':
            return self._send(200, {'project': 'SWYNEX Task 02 - Build Application API', 'endpoints': {
                'create': 'POST /applications', 'list': 'GET /applications',
                'status': 'PATCH /applications/<application_id>/status', 'health': 'GET /health'}})
        if parsed.path == '/health':
            return self._send(200, {'status': 'ok'})
        if parsed.path == '/applications':
            status_filter = parse_qs(parsed.query).get('status', [None])[0]
            conn = connect(DB_PATH)
            try:
                if status_filter:
                    rows = conn.execute('SELECT application_id, role, status, submitted_date, reviewer_role FROM applications WHERE status=? ORDER BY application_id', (status_filter,)).fetchall()
                else:
                    rows = conn.execute('SELECT application_id, role, status, submitted_date, reviewer_role FROM applications ORDER BY application_id').fetchall()
            finally:
                conn.close()
            records = [dict(r) for r in rows]
            return self._send(200, {'count': len(records), 'applications': records})
        return self._send(404, {'error': 'Endpoint not found.'})

    def do_POST(self):
        if urlparse(self.path).path != '/applications':
            return self._send(404, {'error': 'Endpoint not found.'})
        payload, error = self._body_json()
        if error:
            return self._send(400, {'error': error})
        if not isinstance(payload, dict):
            return self._send(400, {'error': 'Request body must be a JSON object.'})
        missing = [f for f in FIELDS if f not in payload or payload[f] is None or str(payload[f]).strip() == '']
        if missing:
            return self._send(400, {'error': 'Missing or empty required fields.', 'fields': missing})
        item = {f: str(payload[f]).strip() for f in FIELDS}
        if item['role'] not in ALLOWED_ROLES:
            return self._send(422, {'error': 'Invalid role.', 'allowed_values': sorted(ALLOWED_ROLES)})
        if item['status'] not in ALLOWED_STATUSES:
            return self._send(422, {'error': 'Invalid status.', 'allowed_values': sorted(ALLOWED_STATUSES)})
        if item['reviewer_role'] not in ALLOWED_REVIEWERS:
            return self._send(422, {'error': 'Invalid reviewer_role.', 'allowed_values': sorted(ALLOWED_REVIEWERS)})
        conn = connect(DB_PATH)
        try:
            conn.execute('INSERT INTO applications (application_id, role, status, submitted_date, reviewer_role) VALUES (?, ?, ?, ?, ?)', tuple(item[f] for f in FIELDS))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.rollback()
            conn.close()
            return self._send(409, {'error': 'application_id already exists.'})
        finally:
            try: conn.close()
            except Exception: pass
        return self._send(201, {'message': 'Application created.', 'application': item})

    def do_PATCH(self):
        suffix = '/status'
        parsed_path = urlparse(self.path).path
        prefix = '/applications/'
        if not (parsed_path.startswith(prefix) and parsed_path.endswith(suffix)):
            return self._send(404, {'error': 'Endpoint not found.'})
        application_id = parsed_path[len(prefix):-len(suffix)].strip('/')
        payload, error = self._body_json()
        if error:
            return self._send(400, {'error': error})
        if not isinstance(payload, dict) or payload.get('status') is None or str(payload.get('status')).strip() == '':
            return self._send(400, {'error': 'JSON body with a non-empty status is required.'})
        new_status = str(payload['status']).strip()
        if new_status not in ALLOWED_STATUSES:
            return self._send(422, {'error': 'Invalid status.', 'allowed_values': sorted(ALLOWED_STATUSES)})
        conn = connect(DB_PATH)
        try:
            cur = conn.execute('UPDATE applications SET status=? WHERE application_id=?', (new_status, application_id))
            if cur.rowcount == 0:
                conn.rollback()
                return self._send(404, {'error': 'Application not found.', 'application_id': application_id})
            conn.commit()
            row = conn.execute('SELECT application_id, role, status, submitted_date, reviewer_role FROM applications WHERE application_id=?', (application_id,)).fetchone()
        finally:
            conn.close()
        return self._send(200, {'message': 'Application status updated.', 'application': dict(row)})

    def log_message(self, fmt, *args):
        # Keep terminal output concise for demonstration.
        pass

def create_server(host='127.0.0.1', port=5000):
    initialize_database(DB_PATH, CSV_PATH)
    return ThreadingHTTPServer((host, port), APIHandler)

if __name__ == '__main__':
    server = create_server(host='0.0.0.0', port=int(os.environ.get('PORT', '5000')))
    print(f'API running at http://127.0.0.1:{server.server_port}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
