# Fast Foodie — LiveKit AI Voice Ordering System

An end-to-end voice AI ordering application for a fast-food restaurant (**Fast Foodie**) powered by **LiveKit Agents**, **FastAPI**, and **React + TypeScript**. Customers can browse the menu in the browser, start a real-time voice call with an AI order taker, place new pickup/delivery orders, or modify and cancel existing pending orders.

## Demo

[![Watch Demo Video](https://img.shields.io/badge/%E2%96%B6%20Watch%20Demo%20Video-Streamable-0F90FA?style=for-the-badge)](https://streamable.com/1ff0e9)

## Features

- **Real-Time Voice Ordering**: Natural, low-latency voice conversations using LiveKit WebRTC, Deepgram STT, OpenAI LLM, and Cartesia TTS.
- **Smart Menu & Cart Handling**: Supports item sizes, add-ons (extras), ingredient removals, custom notes, fuzzy menu matching, and STT keyterm boosting for restaurant-specific items.
- **Full Order Lifecycle**:
  - Place new **pickup** or **delivery** orders with customer name, phone number, and address validation.
  - Look up existing orders by order number, modify items/quantities if still `pending`, or cancel the entire order with confirmation.
  - Server-side price calculation so totals are always authoritative.
- **Interactive Web Client**: React + TypeScript UI with live menu browsing, microphone controls, audio visualizer, and session status indicators.
- **Secure Architecture**: Per-session LiveKit JWT room tokens minted on the backend and `X-API-Key` authentication protecting order endpoints between the agent and backend.

## Architecture

```mermaid
flowchart LR
    Client["React Web Client<br/>(livekit-client)"]
    Backend["FastAPI Backend<br/>(livekit-backend)"]
    DB[("PostgreSQL / SQLite")]
    LK["LiveKit Cloud"]
    Agent["LiveKit Voice Agent<br/>(livekit-agent)"]

    Client -- "GET /menu & POST /token" --> Backend
    Client <-- "WebRTC Audio" --> LK
    LK <-- "Agent Session (STT / LLM / TTS)" --> Agent
    Agent -- "Menu & Orders API (X-API-Key)" --> Backend
    Backend <--> DB
```

## Tech Stack

| Component | Stack |
| --- | --- |
| **Frontend** (`livekit-client`) | React 18, TypeScript, Vite, `@livekit/components-react`, `livekit-client`, Lucide Icons |
| **Backend** (`livekit-backend`) | FastAPI, SQLAlchemy 2, Pydantic Settings, LiveKit Server SDK (`livekit-api`), PostgreSQL / SQLite |
| **Voice Agent** (`livekit-agent`) | Python, `livekit-agents`, LiveKit Inference (Deepgram STT, OpenAI LLM, Cartesia TTS), `httpx`, Docker |

## Project Structure

```text
.
├── livekit-backend/            # FastAPI server (menu, LiveKit tokens, orders DB)
│   ├── app/
│   │   ├── main.py             # FastAPI app & CORS setup
│   │   ├── config.py           # Environment settings
│   │   ├── database.py         # SQLAlchemy models (Order, OrderItem)
│   │   ├── security.py         # X-API-Key verification for agent requests
│   │   ├── menu_service.py     # Menu loading & pricing logic
│   │   └── routers/            # /menu, /token, /orders endpoints
│   ├── data/menu.json          # Restaurant menu data (items, sizes, add-ons)
│   └── .env.example
├── livekit-agent/
│   └── agent/                  # LiveKit Voice Agent worker
│       ├── src/
│       │   ├── agent.py        # OrderAgent & function tools
│       │   ├── backend_helper.py # Async HTTP client for FastAPI backend
│       │   ├── models.py       # Cart & MenuIndex models
│       │   └── utility.py      # Prompts, model config & fuzzy matching
│       ├── Dockerfile          # Production container build
│       ├── livekit.toml.example
│       └── .env.example
└── livekit-client/             # React + Vite web frontend
    ├── src/
    │   ├── api/                # Backend fetch helpers
    │   ├── ui/                 # Voice agent & menu panels
    │   ├── components/         # Reusable UI components
    │   └── utils/              # Types, strings & helpers
    └── .env.example
```

## Prerequisites

- **Python 3.13+** (backend) and **Python 3.11+** (agent) with [uv](https://docs.astral.sh/uv/) installed
- **Node.js 18+** and **npm**
- A [LiveKit Cloud](https://cloud.livekit.io/) project (for `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`)
- A **PostgreSQL** database (e.g., Neon) or local **SQLite** (`sqlite:///./orders.db`)

## Local Setup

### 1. Backend (`livekit-backend`)

```bash
cd livekit-backend
cp .env.example .env
```

Fill in `.env` with your LiveKit credentials, `AGENT_API_KEY`, `CORS_ORIGINS` (e.g. `http://localhost:5173`), and `DATABASE_URL`.

Install dependencies and run the server:

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

### 2. Voice Agent (`livekit-agent/agent`)

```bash
cd livekit-agent/agent
cp .env.example .env
```

Fill in `.env` with your LiveKit credentials, `FASTFOODIE_API_URL=http://localhost:8000`, and matching `FASTFOODIE_API_KEY` (same as `AGENT_API_KEY` in the backend).

Install dependencies and start the agent in dev mode:

```bash
uv sync
uv run src/agent.py dev
```

### 3. Web Client (`livekit-client`)

```bash
cd livekit-client
cp .env.example .env
```

Ensure `VITE_API_URL` points to your backend (default: `http://localhost:8000`).

Install dependencies and start the dev server:

```bash
npm install
npm run dev
```

Open `http://localhost:5173` in your browser, allow microphone access, and start placing your order by voice.

## API Endpoints

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/menu` | Public | Returns restaurant menu, categories, sizes, add-ons, and removals |
| `POST` | `/token` | Public | Generates a 30-minute LiveKit JWT token and unique room for a customer |
| `POST` | `/orders` | `X-API-Key` | Creates a new order and computes authoritative totals |
| `GET` | `/orders` | `X-API-Key` | Lists all orders |
| `GET` | `/orders/{order_id}` | `X-API-Key` | Retrieves a single order by ID |
| `PATCH` | `/orders/{order_id}` | `X-API-Key` | Updates items of a `pending` order |
| `PATCH` | `/orders/{order_id}/status` | `X-API-Key` | Updates order status |
| `POST` | `/orders/{order_id}/cancel` | `X-API-Key` | Cancels a `pending` order |

## Deployment

- **Voice Agent**: Deploy to LiveKit Cloud using the included `livekit-agent/agent/Dockerfile` and your `livekit.toml` configuration (`cp livekit.toml.example livekit.toml`).
- **Backend**: Deploy `livekit-backend` to any Python hosting platform (e.g., Render, Railway, Fly.io) with the environment variables from `.env.example`.
- **Frontend**: Build `livekit-client` with `npm run build` and deploy the `dist/` output to Vercel, Netlify, or Cloudflare Pages with `VITE_API_URL` set to your deployed backend URL.

## License

Copyright (c) 2026 Ahmad Hayat. All rights reserved. See [LICENSE](./LICENSE) for details.
