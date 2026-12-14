# CNC Production Planning & Control Website

A Streamlit prototype for the B.Tech project **AI-Based Production Planning and Control System for CNC Job Shops**.

## Modules
- Dashboard: target vs actual, job status, delayed/active jobs, machine and manpower availability.
- Job Management: add/edit jobs and export CSV.
- Machine Management: machine capability, availability, hours/day and hourly cost.
- Operator Skills: skill matrix and operator availability.
- Production Scheduling: transparent rule-based machine/operator allocation.
- Production Updates: record produced quantity and update job progress.
- Costing & Reports: indicative machine-hour costing and CSV exports.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Open the local URL shown in the terminal (usually http://localhost:8501).

## Deploy with GitHub + Streamlit Community Cloud
1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and `README.md`.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Choose **Create app**, select the repository, branch, and `app.py`.
4. Deploy. Streamlit will install packages from `requirements.txt`.

## Important prototype limitations
- Demo records are provided. Changes are stored in Streamlit session state and are not durable database storage.
- Scheduling uses a simple rule-based heuristic; it is **not** a trained AI model, MILP solver, or validated optimizer.
- The schedule is a one-day allocation demonstration, not a complete multi-day operation-routing scheduler.
- No authentication, role permissions, live CNC/PLC/IoT connection, automatic downtime sensing, or cloud database is included.
- Costing uses machine hourly rates and planned hours only; it is an estimate, not a complete manufacturing cost model.
- Dashboard utilization values are illustrative calculations from the available-hours field, not live machine telemetry.

Before academic submission, replace demo data with verified shop-floor data, test each workflow, and include screenshots and actual results.
