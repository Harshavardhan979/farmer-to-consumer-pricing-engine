# Technology Stack

## Overview

| Layer | Technology | Role |
|-------|------------|------|
| Frontend | React + Vite + TypeScript | Farmer-facing web application |
| UI | shadcn/ui + Tailwind CSS | Component library and styling |
| Charts | Recharts (future) | Data visualization |
| Backend | Python + FastAPI | REST API and business logic |
| Server | Uvicorn | ASGI server for FastAPI |
| Validation | Pydantic | Request/response schemas and settings |
| Database | PostgreSQL 16 | Persistent data storage |
| Containers | Docker Compose | Local PostgreSQL development |
| ML Training | Google Colab | Data science and model training |
| ML Inference | FastAPI + `.pkl` files | Serve trained models |
| Package Manager (JS) | npm | Frontend dependency management |

## Frontend

### React + Vite + TypeScript

- **React** — UI framework
- **Vite** — Fast dev server and build tool
- **TypeScript** — Type-safe JavaScript

### shadcn/ui

- Copy-paste component library built on Radix/Base UI primitives
- Uses Tailwind CSS for styling
- Preset `b1Ymqvgiu` applied during project initialization
- Pointer cursor enabled for buttons

### Tailwind CSS

- Utility-first CSS framework
- Required by shadcn/ui; configured via `@tailwindcss/vite`

### Recharts (planned)

- Charting library for price trends, demand curves, and recommendation visualizations
- To be added when dashboard features are implemented

## Backend

### Python

- Primary backend language

### FastAPI

- Modern async-capable web framework
- Automatic OpenAPI docs at `/docs`
- Type hints and Pydantic integration

### Uvicorn

- ASGI server for running FastAPI in development and production

### Pydantic / pydantic-settings

- Data validation for API schemas
- Environment-based configuration (`DATABASE_URL`, API keys, etc.)

## Database

### PostgreSQL 16

- Relational database for application data
- Runs locally via Docker Compose (`container_name: erp_postgres`)
- Connection via `DATABASE_URL` environment variable (to be wired in a later phase)

## Infrastructure

### Docker Compose

- Manages PostgreSQL container for local development
- Persistent volume for database data
- Environment variables for credentials (no hardcoded secrets)

## Machine Learning

### Google Colab (training)

- All data collection, preprocessing, feature engineering, training, and evaluation
- Models exported as `.pkl` files

### FastAPI (inference)

- Loads `.pkl` files from `backend/models/`
- Runs predictions on incoming requests
- No training code in this repository

## Development Tools

| Tool | Purpose |
|------|---------|
| npm | Frontend package management |
| Python venv | Backend isolated environment |
| Git | Version control |
| ESLint / Prettier | Frontend code quality (from Vite scaffold) |

## Explicitly Not Used

- pnpm, yarn, bun (npm only)
- Material UI, Ant Design, Bootstrap (shadcn/ui only)
- Separate ML application folder in this repo
- Microservices architecture (monolith for simplicity)
