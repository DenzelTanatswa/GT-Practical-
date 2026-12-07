# Wiremit Transfers API

Take-home practical for the Wiremit Graduate Trainee (Engineering) role.

## Focus

I chose to focus on a clear, validated backend API backed by PostgreSQL.

## Database assumptions

- Monetary values are stored as `NUMERIC(12, 2)` so cents are not subject to binary floating-point rounding.
- A transfer's recipient must belong to the same customer, enforced by a composite foreign key.
- The monthly totals query includes every transfer status and includes customers with no transfers this month as zero.
- Sample names, email addresses, and account references are fictional test data.

## Status

The database scripts, fee calculation, API routes, Docker setup, CI workflow, and tests are in place.

## Start the service

In PowerShell, from the repository folder:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build
```

The API is at <http://localhost:8000>; interactive API docs are at <http://localhost:8000/docs>.
PostgreSQL loads `schema.sql` and `seed.sql` when its data volume is first created. If you change either file and need a fresh database, run `docker compose down -v` before starting again; this deletes the local database volume.

## Run the tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

## Useful demo commands

Create a valid transfer:

```powershell
$body = @{ customerId = 1; recipientId = 1; amount = '50.00' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/transfers -ContentType 'application/json' -Body $body
```

Try an invalid amount by changing `50.00` to `9.99`; the API returns HTTP 400. Cancel a pending transfer using its returned ID:

```powershell
Invoke-RestMethod -Method Patch -Uri http://localhost:8000/transfers/TRANSFER_ID/cancel
```

Run the three SQL queries against the seeded database:

```powershell
Get-Content .\queries.sql | docker compose exec -T db psql -U wiremit -d wiremit
```

## Next steps

With more time, I would add authentication and idempotency keys, use a migration tool for schema changes, and add integration tests against a temporary PostgreSQL database.

