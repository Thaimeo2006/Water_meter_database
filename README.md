# Water Meter Database

A FastAPI backend for managing water-meter locations, customers, meter readings, and reading history. The service uses SQL Server through SQLAlchemy and stores uploaded images and coordinate files on the server.

## Features

- Employee login with JWT bearer tokens.
- Search customers and meter-reading records.
- Find unrecorded meters near a user's location.
- Register meters and save, update, or delete meter readings.
- Retrieve reading history and export it as an Excel file.
- Export a ZIP dataset for the AI development workflow.
- SQLAdmin interface for managing database models.

## Requirements

- Python 3.12 or later.
- SQL Server and a database named `Meter`.
- Microsoft ODBC Driver 18 for SQL Server.
- The Python dependencies listed in `requirements.txt`.

On Debian/Ubuntu, install the Microsoft ODBC Driver 18 and `unixodbc-dev` before installing `pyodbc`. The Dockerfile installs these system dependencies in its Python 3.12 image.

## Configuration

The application reads configuration and credentials from files in the project root. These files are local and must not be committed:

```text
config.json
password/
  database_url.txt
  jwt_secret_key.txt
  token_for_ai_dev.txt
  admin_account.json
```

`database_url.txt` contains a SQLAlchemy SQL Server connection URL, for example:

```text
mssql+pyodbc://sa:<URL-ENCODED-PASSWORD>@127.0.0.1:1433/Meter?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes
```

Use the actual SQL Server address, database, and credentials for your environment. URL-encode special characters in the password.

`jwt_secret_key.txt` should contain a securely generated secret; the project includes `change_password/new_jwt_secret_key.py` to generate one. `token_for_ai_dev.txt` contains the token required by the AI dataset export endpoint. `admin_account.json` contains the admin username and password hash used by SQLAdmin, with the fields `username` and `password_hash`.

`config.json` provides application settings, including the public host/IP, JWT algorithm, session expiration periods, timezone offset, and nearby-meter search defaults. Keep secrets out of this file and out of source control.

The app creates the `images/` and `coordinates/` directories as needed. Ensure the process can write to them and that they persist when running in a container.

## Install and run locally

From the project root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
./run.sh
```

`run.sh` activates `.venv` and starts Uvicorn on `0.0.0.0:8000`. Alternatively:

```bash
source .venv/bin/activate
uvicorn server:app --host 0.0.0.0 --port 8000
```

When the server is running, interactive API documentation is available at:

```text
http://localhost:8000/docs
```

## Run with Docker

Build the image:

```bash
docker build -t water-meter-database .
```

Provide the required configuration and secret files at runtime, and persist the upload directories. For example, after preparing `config.json` and `password/` locally:

```bash
docker run --name water-meter-database \
  -p 8000:8000 \
  -v "$PWD/config.json:/app/config.json:ro" \
  -v "$PWD/password:/app/password:ro" \
  -v "$PWD/images:/app/images" \
  -v "$PWD/coordinates:/app/coordinates" \
  water-meter-database
```

Make sure the SQL Server address in the connection URL is reachable from inside the container. Do not bake credentials or tokens into the image.

## API overview

Most endpoints require an `Authorization: Bearer <session_token>` header. Obtain a token by logging in. Endpoints that accept `Form` or `File` parameters use `multipart/form-data`; query parameters are passed in the URL.

| Method | Path | Purpose | Authentication |
| --- | --- | --- | --- |
| `POST` | `/auth/login` | Log in with `username` and `password` form fields | No |
| `POST` | `/auth/logout` | Log out (the client should discard its token) | Bearer token |
| `GET` | `/customer/search?keyword=...` | Search customers | Bearer token |
| `GET` | `/search/customer?keyword=...` | Search customers | Bearer token |
| `GET` | `/search/record?record_id=...` | Retrieve a reading and associated customer/meter details | Bearer token |
| `GET` | `/meter/nearby?latitude=...&longitude=...` | Find nearby meters not yet recorded today; supports `radius` and `limit` | Bearer token |
| `POST` | `/meter/new` | Register a meter using `identity_number`, `address`, `latitude`, and `longitude`; optionally set `force_add` | Bearer token |
| `POST` | `/meter-record/check_and_save` | Save a reading; accepts meter, reading, image (optional for manual entries), and coordinates form/file fields | Bearer token |
| `PUT` | `/meter-record/{record_id}` | Update a reading (only the latest unpaid reading created by the current user) | Bearer token |
| `DELETE` | `/meter-record/{record_id}` | Delete a reading (only the latest unpaid reading created by the current user) | Bearer token |
| `GET` | `/history/` | Retrieve reading history; supports customer and time filters, pagination, and `export_xlsx` | Bearer token |
| `GET` | `/AI-dev/export_record_data` | Download the AI dataset ZIP; requires the `ai_token` header | AI token |

### Example: log in

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -F "username=YOUR_USERNAME" \
  -F "password=YOUR_PASSWORD"
```

Use the returned `session_token` as the bearer token for protected endpoints:

```bash
curl "http://localhost:8000/customer/search?keyword=Nguyen" \
  -H "Authorization: Bearer YOUR_SESSION_TOKEN"
```

### Admin interface

The SQLAdmin interface is available at `/admin`. Sign in with the credentials configured for `admin_account.json`.

## Database notes

SQLAlchemy models are defined in `database.py`. Importing the application initializes tables declared in the models using `Base.metadata.create_all`. Alembic support files are also present for schema migrations.

## Security notes

- Never commit `password/`, production credentials, JWT secrets, or AI tokens.
- Use HTTPS when exposing the service outside a trusted network.
- Restrict access to `/admin` and the AI dataset endpoint.
- Back up the SQL Server database and uploaded `images/` and `coordinates/` directories together.
