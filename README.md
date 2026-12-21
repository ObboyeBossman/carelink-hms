# CareLink HMS — Hospital Management System

**Course:** BIT 329 — Software Engineering / Agile Delivery  
**Student:** Obboye Bossman (`BC/ITS/24/197`)  
**GitHub:** `ObboyeBossman`  

## What CareLink HMS Does
CareLink HMS is a simple hospital management system built for a mid-sized clinic or municipal hospital. It replaces paper folders with one shared system for:
- Staff sign-in and role-based access (Admin, Doctor, Nurse, Receptionist)
- Patient registration, search, and medical record numbers (MRN)
- Appointments, nurse triage vitals, and doctor consultation notes
- Pharmacy stock, lab requests, billing/NHIS claims, and ward beds

## Folder Structure
- `docs/` — Database schema (`schema.sql`) and project documentation
- `src/` — Core Python modules (`auth.py`, `patients.py`)
- `tests/` — Automated unit tests (`test_hms.py`)
- `assignment2/` — Assignment 2 deliverables (backlog, forecast, flow data, charts, analysis, PDF)

## Definition of Done (DoD)
A story moves to **Done** only when:
1. All acceptance criteria are met.
2. Code or documentation is pushed to GitHub.
3. Unit tests pass (`python3 -m unittest discover -s tests`).
4. At least one teammate reviews the work.
