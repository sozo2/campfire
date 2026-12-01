# campfire

A single-page React app and a small Python API.

## Versions

Installed versions:

- Python 3.10.0 (the project requires 3.10 or newer)
- Node.js 22.23.3
- React 19.3.1
- Vite 7.3.8
- FastAPI 0.162.5
- Uvicorn 0.54.0
- pytest 8.4.2
- concurrently 9.2.5

## Setup

```sh
npm run setup
```

## Run

Start the API and the frontend together:

```sh
npm run dev
```

Or run them separately:

```sh
npm run backend   # http://127.0.0.1:8000
npm run frontend  # http://127.0.0.1:5173
```

The frontend proxies `/api` to the API, so `GET /api/income-statement` hits `GET /income-statement`.

## Tests

Python tests live in `backend/tests` and run with pytest:

```sh
npm test
```
