# Spendly API

A small REST API for tracking income and expenses, built with **FastAPI** and **Pydantic v2**.
Data is stored in JSON files, so it runs with no database to set up.

## Features

- **Categories:** create and list them. Each one is either `income` or `expense`, and names must be unique (case-insensitive).
- **Transactions:** full create, read, update and delete.
  - Partial updates: send only the fields you want to change.
  - Soft delete: deleted records stay in the file, marked with `deleted_at`, and are hidden from every read.
- **Filters** on the transaction list: type, category, date range, minimum amount, and a result limit.
- **Balance:** total income, total expenses and the balance, computed fresh on every request.
- **Validation:** every input is checked by Pydantic. Bad input returns a clear error instead of reaching the data.

## Quick start

Requires Python 3.11 or newer.

```bash
git clone https://github.com/OoZz26/spendly-api.git
cd spendly-api
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install and run:

```bash
pip install -r requirements.txt
fastapi dev app/main.py
```

Then open the interactive docs at **http://127.0.0.1:8000/docs** to try every endpoint from your browser.

## Endpoints

### Categories

| Method | Path | Description | Success |
|---|---|---|---|
| `POST` | `/categories` | Create a category | `201` |
| `GET` | `/categories` | List all categories | `200` |

### Transactions

| Method | Path | Description | Success |
|---|---|---|---|
| `POST` | `/transactions` | Create a transaction | `201` |
| `GET` | `/transactions` | List transactions, newest first, with optional filters | `200` |
| `GET` | `/transactions/balance` | Total income, total expenses and balance | `200` |
| `GET` | `/transactions/{id}` | Get one transaction | `200` |
| `PUT` | `/transactions/{id}` | Update the fields you send | `200` |
| `DELETE` | `/transactions/{id}` | Soft-delete a transaction | `204` |

**Filters for `GET /transactions`** (all optional):

| Query parameter | Example | Meaning |
|---|---|---|
| `type` | `expense` | Only income or only expenses |
| `category_id` | `2` | Only this category |
| `date_from` | `2026-12-01` | On or after this date |
| `date_to` | `2026-12-31` | On or before this date |
| `min_amount` | `10` | Amount of at least this value |
| `limit` | `20` | At most this many results (1 to 500, default 100) |

## Data model

**Category**

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Set by the server |
| `name` | string | 1 to 100 characters, unique, surrounding spaces trimmed |
| `type` | `income` or `expense` | Required |

**Transaction**

| Field | Type | Rules |
|---|---|---|
| `id` | integer | Set by the server, never reused |
| `type` | `income` or `expense` | Required |
| `title` | string | 1 to 100 characters |
| `category_id` | integer | Must be an existing category |
| `amount` | decimal | Greater than 0, at most 2 decimal places, always positive (`type` decides whether it adds or subtracts) |
| `transaction_date` | date | Defaults to today, cannot be in the future |
| `note` | string or null | Optional, up to 300 characters |

Amounts are stored as `Decimal`, not `float`, so totals never pick up rounding errors.
In JSON responses they appear as strings, such as `"25.50"`, to keep their exact value.

### Example request

`POST /transactions`

```json
{
  "type": "expense",
  "title": "Groceries",
  "category_id": 2,
  "amount": "25.50",
  "note": "Weekly shopping"
}
```

The response (`201`) returns the same fields plus the new `id`, with `transaction_date` set to today.

## Errors

Every error response has a `detail` field explaining the problem.

| Status | When |
|---|---|
| `400` | `date_from` is after `date_to` |
| `404` | The transaction doesn't exist, or was deleted |
| `409` | A category with that name already exists |
| `422` | Invalid input, or `category_id` points to a category that doesn't exist |

## Project structure

The app is a layered monolith. Each layer only calls the one below it.

```
app/
├── main.py           # Creates the app, includes the routers, maps errors to status codes
├── exceptions.py     # Application errors (plain Python, no HTTP)
├── routers/          # HTTP layer: paths, parameters, status codes
├── services/         # Business rules: ids, validation across records, soft delete, balance
├── repositories/     # Reads and writes the JSON files
└── schemas/          # Pydantic models and enums
data/
├── categories.json
└── transactions.json
```

A request flows **router → service → repository → JSON file**.
Services raise plain Python exceptions, and a single handler in `main.py` turns each one into the right status code.
This keeps business logic independent of HTTP.

## Design decisions

- **Ids are the highest existing id plus one**, counting deleted records too, so an id is never reused.
- **The full list is always saved**, never just the active records, so soft-deleted records are kept.
- **The balance is calculated, not stored**, so it can never drift out of sync after an update or delete.
- **Soft-deleted and missing records both return 404**, so the client can't tell them apart.

## Limitations

- JSON file storage suits learning and small personal use. It isn't safe for several users writing at the same time.
- There is no authentication, so anyone who can reach the API can change the data.
- Categories can't be updated or deleted yet.
