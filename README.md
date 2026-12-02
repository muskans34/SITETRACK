# SiteTrack

A Django web app for small construction contractors to track sites,
budgets, labour attendance, and expenses.

## Problem
Contractors often track sites in notebooks and WhatsApp, so they can't see
profit per site, wages are disputed, and costs overrun unnoticed.

## Features
- Site management with budgets
- Expense tracking by category
- Labour attendance with automatic wage calculation
- Login-protected dashboard

## Tech stack
Python, Django, SQLite, Bootstrap

## Run locally
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `SECRET_KEY`
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

## Roadmap
- [x] Sites, expenses, login
- [x] Workers and attendance models
- [ ] Daily attendance page
- [ ] Materials and stock
- [ ] Payments and PDF invoices
- [ ] Dashboard charts