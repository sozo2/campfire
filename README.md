# campfire

A single-page React app and a small Python API.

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
