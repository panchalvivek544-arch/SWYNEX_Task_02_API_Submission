# SWYNEX Internship – Task 02: Build Application API

## Task brief alignment
This API implements the required create, list, and status endpoints for the simulated recruitment portal. It uses the supplied fictional practice records only.

## Technology
- Python 3 standard library (`http.server`, `sqlite3`, `json`, `csv`)
- SQLite local database
- `unittest` for automated API validation

No third-party package installation is required.

## Supplied inputs preserved
- `data/practice-data.csv`: original 24-record, 5-field practice dataset.
- `data/data-dictionary.csv`: supplied field dictionary.
- `data/mock-input.json`: supplied mock JSON input.
- `validation-template-original.csv`: original supplied validation template.

## Fields and decisions
| Field | Handling |
|---|---|
| `application_id` | Synthetic identifier; stored as TEXT to preserve exact value |
| `role` | Supplied fictional values: `owner`, `agent`, `requester` |
| `status` | Supplied values: `pending`, `open`, `closed` |
| `submitted_date` | Preserved exactly as supplied |
| `reviewer_role` | Supplied values: `recruiter`, `viewer` |

**Date limitation:** The dictionary describes `submitted_date` as ISO date/time, but supplied rows contain placeholders such as `Submitted Date 1`. The API preserves these strings and does not invent dates. Real ISO-8601 values are needed before strict date parsing can be enabled.

The allowed role/status/reviewer values are based on values present in the supplied fictional dataset and are documented constraints for this practice API.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API overview |
| GET | `/health` | Health check |
| POST | `/applications` | Create an application |
| GET | `/applications` | List all applications |
| GET | `/applications?status=pending` | Filter applications by status |
| PATCH | `/applications/<application_id>/status` | Update an application's status |

### Create example
`POST /applications`
```json
{
  "application_id": "APPLICATION-TEST-100",
  "role": "owner",
  "status": "pending",
  "submitted_date": "Submitted Date 1",
  "reviewer_role": "recruiter"
}
```

### Update status example
`PATCH /applications/APPLICATION-0001/status`
```json
{"status": "closed"}
```

## Validation rules
- All five fields are required when creating a record.
- `application_id` must be unique.
- `role`: `owner`, `agent`, or `requester`.
- `status`: `pending`, `open`, or `closed`.
- `reviewer_role`: `recruiter` or `viewer`.
- Missing/empty fields: HTTP 400.
- Unsupported role/status/reviewer value: HTTP 422.
- Duplicate ID: HTTP 409.
- Unknown application during status update: HTTP 404.

## Run locally
1. Install Python 3.
2. Extract this ZIP and open a terminal in the project folder.
3. Run `python app.py`.
4. Open `http://127.0.0.1:5000/` in a browser or use an API client.
5. Run tests with `python -m unittest discover -s tests -v`.

The database `applications.db` is created automatically and seeded from the supplied CSV only when the table is empty. Existing rows are not overwritten on restart.

## Validation evidence
See `validation-results.csv` and `evidence/test-run.txt`. The suite checks a normal create, empty input, invalid status, listing the 24 seeded records, and updating an existing record's status.

## Assumptions and limitations
1. This is a fictional practice case, not a real client engagement.
2. Authentication, production authorization, frontend, deployment, and external integrations are outside the stated Task 02 scope.
3. `submitted_date` placeholders are retained because the source does not provide actual dates.
4. SQLite is local demonstration storage; a deployed multi-user service needs further security and operational design.
5. No passwords, API keys, real student/customer records, or confidential files are included.
