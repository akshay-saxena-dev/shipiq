# ShipIQ — Cargo Allocation Optimization Service

A REST API for optimizing cargo allocation across ship tanks in maritime logistics. Built with FastAPI and Pydantic V2.

---

## How It Works

The service uses a **greedy allocation algorithm**:
- Tanks are sorted by capacity (largest first)
- Cargos are sorted by volume (largest first)
- Each tank is filled with the cargo that has the most remaining volume
- A cargo can be split across multiple tanks; each tank holds only one cargo type
- Objective: maximize total loaded volume

---

## Project Structure

```
shipiq/
├── app/
│   ├── api/routes/cargo.py       # API endpoints
│   ├── models/cargo.py           # Cargo, Tank, InputPayload models
│   ├── models/allocation.py      # AllocationResult, OptimizeResponse models
│   ├── services/
│   │   ├── allocation_service.py # Greedy allocation logic
│   │   └── session_store.py      # In-memory session state
│   └── main.py                   # FastAPI app entry point
├── config/settings.py            # App settings via pydantic-settings
├── tests/
│   ├── unit/                     # Unit tests for models and allocation
│   └── integration/              # Integration tests for API endpoints
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/input` | Submit cargo and tank data |
| `POST` | `/api/v1/optimize` | Run allocation optimization |
| `GET` | `/api/v1/results` | Retrieve last allocation result |
| `DELETE` | `/api/v1/reset` | Clear all input and results |
| `GET` | `/health` | Health check |

Interactive docs available at `/docs` (Swagger) and `/redoc`.

---

## Quickstart

### Local

```bash
# Clone and enter project
git clone <repo-url> && cd shipiq

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run the server
uvicorn app.main:app --reload
```

API available at `http://localhost:8000`

### Docker

```bash
docker compose up --build
```

---

## Example Usage

**1. Submit input:**
```bash
curl -X POST http://localhost:8000/api/v1/input \
  -H "Content-Type: application/json" \
  -d '{
    "cargos": [{"id": "C1", "volume": 3000}, {"id": "C2", "volume": 1500}],
    "tanks":  [{"id": "T1", "capacity": 2000}, {"id": "T2", "capacity": 1500}, {"id": "T3", "capacity": 1000}]
  }'
```

**2. Run optimization:**
```bash
curl -X POST http://localhost:8000/api/v1/optimize
```

**3. Get results:**
```bash
curl http://localhost:8000/api/v1/results
```

---

## Configuration

All settings can be overridden via environment variables or a `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `ShipIQ Cargo Optimization Service` | Application name |
| `APP_VERSION` | `1.0.0` | Application version |
| `APP_ENV` | `development` | Environment name |
| `DEBUG` | `true` | Debug mode |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |
| `LOG_LEVEL` | `info` | Logging level |

---

## Running Tests

```bash
pytest
```

```bash
pytest tests/unit/        # unit tests only
pytest tests/integration/ # integration tests only
```

---

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) `0.135.3`
- [Pydantic V2](https://docs.pydantic.dev/latest/) `2.12.5`
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) `2.13.1`
- [Uvicorn](https://www.uvicorn.org/) `0.43.0`
- [pytest](https://pytest.org/) `9.0.2` + [pytest-asyncio](https://pytest-asyncio.readthedocs.io/) `1.3.0`
- [httpx](https://www.python-httpx.org/) `0.28.1`
