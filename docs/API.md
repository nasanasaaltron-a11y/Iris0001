# Local HTTP contract

Use the exact loopback address printed at startup. The default is `http://127.0.0.1:8765`. [server.py](../backend/server.py) serves the UI and API. This is an internal, single-user protocol.

- `GET /`, `/app.css`, `/app.js` and `/iris.svg` serve explicit files.
- `GET /api/health` returns `{"status":"ok","database":true,"frontend":true}` or HTTP 503 when the schema or a required file is unavailable. It does not check generation, browser behavior or write permission.
- `POST /api` accepts a JSON object, `Content-Type: application/json` and `X-IRIS: local`. Require the same origin for browser clients. Each scoped request includes a positive integer `project`. All text inputs must be nonblank and contain no null bytes.

## Actions

| Action | Fields beyond action and project | Success response |
| --- | --- | --- |
| `newProject` | `name` up to 50 characters. No project required | New `id` |
| `models` | No project required | `models`, `modes`, `error`. An offline discovery may return 200 with an error string |
| `state` | None | Project list plus selected project's reviews without source, tasks and last 30 exchanges |
| `preview` | `name` up to 100 characters, `source` up to 50,000 | `findings` and full `total` without a save |
| `previewChanges` | `files`, an array of 1–12 objects with `path` and `source`, at most 50,000 characters in total | Normalized files, findings and total. No data is saved or executed. See [review limits](REVIEW.md). |
| `specialists` | None | Fourteen advisory specialist profiles, each with its stated limitations |
| `suggestSpecialist` | `message` up to 5,000 characters | Trained category and keyword-based profile suggestions. Neither is applied automatically or persisted |
| `review` | Same as preview | Saved review including source and ID |
| `open` | Review `id` | Saved review including feedback |
| `feedback` | Review `id`, `note` up to 2,000 characters | Replacement `feedback` value |
| `task` | `title` up to 200, optional linked `review` ID | New or existing linked task `id` |
| `status` | Task `id`, boolean `done` | Saved `done` |
| `ask` | `mode` up to 50, installed `model` up to 200, `message` up to 5,000, optional known `specialist` | Exchange `id`. Refresh state for the answer. Specialist histories are separated by project and specialist |

### Read-only example

In PowerShell, start IRIS in one terminal and run this in a second terminal. Use the displayed port if it differs.

```powershell
$base = 'http://127.0.0.1:8765'
Invoke-RestMethod -Uri "$base/api/health"
$body = @{action='preview'; project=1; name='sample.py'; source='result = 2 / 0'} | ConvertTo-Json
Invoke-RestMethod -Uri "$base/api" -Method Post -Headers @{'X-IRIS'='local'} -ContentType 'application/json' -Body $body
```

A fresh workspace returns one `PY107` error at line 1. Each finding has `line`, `rule`, `level`, `title` and `detail`. Only the first 75 are returned or stored. Check `total` for truncation.

## Failure handling

The application returns an `error` string for rejected requests. Check HTTP 400 for validation or busy model, 403 for the local boundary, 404 for an unknown route, 413 for missing or invalid-size bodies, 415 for media type, 500 for internal failure and 503 for failed chat. Request bodies are capped at 650,000 bytes. Readiness has its own response shape. Avoid blindly retrying writes. Review saves create new rows.
