# Warehouse Dispatch Tracker  (Assignment ID 111)

A full-stack logistics dashboard that tracks outgoing warehouse shipments and
**automatically flags delayed shipments** (Pending + dispatch date in the past).

## Features
- View all shipments with dispatch date, status and delay information
- Delay is **calculated on every request** - `DELAYED` is never saved in the database
- Update status (Pending / Dispatched / Delivered) from the table
- Statistics cards: Total, Pending, Dispatched, Delivered, Delayed
- Delayed rows are fully highlighted in light red
- Search by shipment number, filter by status, "show only delayed", clear filters
- Auto-refresh every 12 seconds (polling) + manual Refresh button
- Loading, error, empty and success-notification states
- 25 automated backend tests

> Statistics note: "Pending" counts **on-time** pending shipments; late ones are counted
> under "Delayed". So Total = Pending + Dispatched + Delivered + Delayed.

## Technology stack
| Part | Tools |
|---|---|
| Frontend | React 18, Vite, JavaScript, CSS, Axios, lucide-react (icons) |
| Backend | Python 3.10+, FastAPI, SQLAlchemy 2, Pydantic 2 |
| Database | SQLite (`backend/app.db`) |
| Testing | Pytest, FastAPI TestClient |

## Folder structure
```
warehouse-dispatch-tracker/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup
│   │   ├── database.py          # engine, session, init_db, seed data
│   │   ├── models.py            # shipments table
│   │   ├── schemas.py           # Pydantic models
│   │   ├── routes/shipments.py  # the 2 API endpoints
│   │   └── services/delay_service.py   # reusable delay function
│   ├── tests/ (conftest.py, test_shipments.py, test_delay.py)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── app.db                   # created automatically on first run
├── frontend/
│   ├── src/ (components/, pages/, services/, App.jsx, main.jsx, index.css)
│   ├── package.json, vite.config.js, index.html
├── README.md
└── .gitignore
```

## Requirements
- Python 3.10 or newer
- Node.js 18 or newer
- VS Code (optional)

## Backend setup (Windows 11, run in a terminal)
```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Backend runs at http://127.0.0.1:8000 - interactive docs: http://127.0.0.1:8000/docs

If PowerShell blocks activation, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Frontend setup (second terminal)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Keep the backend running at the same time.
Vite forwards `/api/...` calls to the backend (see `vite.config.js`).

## Database
- File: `backend/app.db` (SQLite), created automatically when the backend first starts.
- One table: `shipments` -> `id` (PK, auto increment), `shipment_number` (String),
  `dispatch_date` (Date), `status` (String).
- 7 sample records are inserted by the app on first start (only if the table is empty).
  Their dates are relative to today, so you always see delayed, due-today and future shipments.
- To reset: stop the backend, delete `backend/app.db`, start again.

## Delay rules
| Status | Dispatch date | Result |
|---|---|---|
| Pending | in the past | **DELAYED** |
| Pending | today or future | PENDING |
| Dispatched | any | NOT DELAYED |
| Delivered | any | COMPLETED |

Code: `backend/app/services/delay_service.py` -> `calculate_delay(status, dispatch_date, today=None)`.
The server's current date (`date.today()`) is used.

## API documentation
### GET /api/shipments
Returns a JSON list (`[]` if no records). Error: `500` on database error.
```json
[{
  "id": 1, "shipment_number": "SHP-2026-001", "dispatch_date": "2026-12-07",
  "status": "Pending", "delay_status": "DELAYED", "is_delayed": true,
  "days_delayed": 5, "delay_message": "Delayed by 5 days"
}]
```

### POST /api/status-update
Request:
```json
{ "id": 1, "status": "Dispatched" }
```
| Code | Meaning |
|---|---|
| 200 | Updated - returns `success`, `message`, and the updated `shipment` |
| 400 | Invalid status (allowed: Pending, Dispatched, Delivered) |
| 404 | Shipment id does not exist |
| 422 | Invalid / missing id or body (e.g. `0`, `-1`, `"abc"`) |
| 500 | Database error |

## Example requests
curl (on Windows use `curl.exe`):
```
curl http://127.0.0.1:8000/api/shipments
curl -X POST http://127.0.0.1:8000/api/status-update -H "Content-Type: application/json" -d "{\"id\":1,\"status\":\"Dispatched\"}"
```
Postman: `GET http://127.0.0.1:8000/api/shipments`, and `POST http://127.0.0.1:8000/api/status-update`
with Body -> raw -> JSON.

## Testing
```
cd backend
.venv\Scripts\activate
pytest -v
```
Covers: database initialisation, fetching, empty database, database error, status update,
invalid ID, non-existing shipment, invalid status, and all delay rules
(pending past / today / future, dispatched, delivered). Tests use an in-memory
database, so your real `app.db` is never changed.

## Troubleshooting
| Problem | Fix |
|---|---|
| Dashboard shows "Cannot reach the backend" | Start the backend first (inside `backend`: `uvicorn app.main:app --reload`) |
| `ModuleNotFoundError: app` | Run commands from the `backend` folder |
| Port 8000 / 5173 already in use | Close the old process, or use `--port 8001` and change `target` in `vite.config.js` |
| `.venv\Scripts\activate` blocked | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Want fresh sample data | Delete `backend/app.db` and restart the backend |
| Backend on another URL | Create `frontend/.env` with `VITE_API_URL=http://127.0.0.1:8000` |
