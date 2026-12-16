# Event Ticket Booking System

A full-stack event discovery and ticket booking platform built for the Incubyte TDD kata. Users can register, sign in, discover and search upcoming events, book tickets, view bookings, and cancel eligible reservations. Administrators can create, update, delete, and add seats to events.

## Tech Stack

- **Frontend:** React, Vite, Tailwind CSS, responsive custom CSS
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL through SQLAlchemy
- **Authentication:** JWT bearer tokens
- **Testing:** Pytest

## Features

- JWT-based registration and login
- Upcoming-event listing and search by name, venue, category, date, and price
- Ticket booking with quantity validation and automatic seat updates
- Past-event and sold-out protection
- Logged-in booking history and cancellation
- Cancellation seat restoration before event start
- Admin event creation, update, delete, and seat addition
- Responsive React single-page interface

## Local Setup

### Prerequisites

- Python 3.10+
- PostgreSQL
- Node.js 20+

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Set `DATABASE_URL` and `TEST_DATABASE_URL` in `backend/.env`, then run:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

API documentation is available at `http://localhost:8000/docs`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Set `VITE_API_URL` to override the API origin.

## API Overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/events`
- `GET /api/events`
- `GET /api/events/search`
- `GET /api/events/:id`
- `PUT /api/events/:id`
- `DELETE /api/events/:id`
- `POST /api/events/:id/book`
- `POST /api/events/:id/add-seats`
- `POST /api/bookings`
- `GET /api/bookings/me`
- `POST /api/bookings/:id/cancel`

## Test Report

Run the backend suite from `backend`:

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

The existing suite covered authentication, event models, search, creation, and updates. Run it after every database or API change.

## Screenshots

Add final desktop and mobile screenshots to a `screenshots/` directory before public submission.

## Deployment

- The React frontend uses a GitHub Actions workflow to publish `frontend/dist` to GitHub Pages.
- The backend includes `render.yaml` for deployment as a Render Python web service.
- The Blueprint provisions free Render web and PostgreSQL instances. The free PostgreSQL database expires after 30 days; see [Render's free instance limits](https://render.com/docs/free).
- Set the GitHub repository Actions variable `VITE_API_URL` to the deployed Render API URL, then rerun the Pages workflow.

## My AI Usage

I used GitHub Copilot as an AI coding assistant throughout this assessment. It helped interpret the attached assessment PDF, inspect and refine the existing FastAPI implementation, create the React/Tailwind SPA, add booking and admin APIs, identify route and validation gaps, and prepare setup documentation.

AI-generated code and boilerplate were reviewed and adjusted locally. I used existing tests and additional build/test commands to validate behavior. AI assistance improved implementation speed and helped surface edge cases, while repository tests and direct code review remained the basis for correctness decisions.