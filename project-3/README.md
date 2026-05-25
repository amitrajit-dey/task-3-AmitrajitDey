# Project 3 — Database Integration
### Full Stack Development | DecodeLabs Batch 2026
**Stack:** Python · Flask · SQLite  
**Domain:** User Management System

---

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
python app.py

# 3. Open the dashboard
http://localhost:5000
```

The SQLite database (`users.db`) is created automatically on first run.

---

## Schema Design — Pillar 1: The Blueprint

```sql
CREATE TABLE users (
    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
    name       TEXT     NOT NULL,
    email      TEXT     NOT NULL UNIQUE,   -- prevents duplicates
    age        INTEGER  NOT NULL CHECK(age >= 18),  -- data integrity
    role       TEXT     NOT NULL DEFAULT 'user',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

| Constraint    | Purpose                                       |
|---------------|-----------------------------------------------|
| `PRIMARY KEY` | Unique identity for every row                 |
| `NOT NULL`    | Critical fields must always be provided       |
| `UNIQUE`      | No two users can share an email               |
| `CHECK`       | Age must be ≥ 18 — enforced at schema level   |
| `DEFAULT`     | Sensible fallbacks for role and created_at    |

---

## REST API — CRUD Mapped to HTTP

| Operation | HTTP Method | Endpoint        | SQL Equivalent  |
|-----------|-------------|-----------------|-----------------|
| Create    | `POST`      | `/users`        | `INSERT INTO`   |
| Read All  | `GET`       | `/users`        | `SELECT *`      |
| Read One  | `GET`       | `/users/<id>`   | `SELECT WHERE`  |
| Update    | `PUT`       | `/users/<id>`   | `UPDATE SET`    |
| Delete    | `DELETE`    | `/users/<id>`   | `DELETE WHERE`  |

---

## Example Requests

### Create a user
```bash
curl -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@email.com", "age": 25, "role": "admin"}'
```

### Get all users
```bash
curl http://localhost:5000/users
```

### Update a user
```bash
curl -X PUT http://localhost:5000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"age": 26}'
```

### Delete a user
```bash
curl -X DELETE http://localhost:5000/users/1
```

---

## Security — Pillar 4: The Shield

All queries use **parameterized statements** — never string concatenation.

```python
# ✅ SAFE — parameterized
conn.execute("SELECT * FROM users WHERE email = ?", (user_input,))

# ❌ VULNERABLE — string concatenation (SQL Injection)
conn.execute("SELECT * FROM users WHERE email = '" + user_input + "'")
```

---

## Project Structure

```
project3/
├── app.py           # Flask app — all CRUD routes
├── database.py      # Schema design + connection helper
├── requirements.txt
├── README.md
├── users.db         # Auto-generated SQLite database
└── templates/
    └── index.html   # Dashboard UI
```
