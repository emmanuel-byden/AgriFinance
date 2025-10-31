# AgriFin Backend (Flask + PostgreSQL + JWT + AgriFin AI Assister)

This is a production-ready Flask scaffold that serves AgriFin AI Assister models with JWT auth, rate-limits, logging, admin logs, and Docker Compose.

Quick start
- cp .env.example .env
- Put trained models into models/agrifin_ai_assister/
- docker-compose up --build

Local (without Docker)
- python -m venv venv && source venv/bin/activate
- pip install -r requirements.txt
- export FLASK_APP=app.py && flask run -p 5000
