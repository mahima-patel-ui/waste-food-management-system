
# Local Food Wastage Management System

**Goal:** Connect surplus food providers with receivers to reduce waste, with insights via SQL + Streamlit.

## Quickstart
```bash
pip install streamlit pandas matplotlib
streamlit run streamlit_app/app.py
```
## Contents
- `data/` CSVs
- `db/food_waste.db` (SQLite with tables loaded)
- `sql/` schema + 15+ queries
- `sql_results/` precomputed CSV outputs
- `streamlit_app/app.py` Streamlit UI (filters + CRUD + analytics)
- `analysis/EDA.ipynb` quick EDA
- `assets/` charts (PNG)
- `docs/` (Video_Script + Checklist)

## Features
- Filter listings by City, Food Type, Meal Type
- CRUD: add, update quantity, delete
- Contacts: provider directory by city
- Analytics: 15+ SQL queries (live & precomputed)

## Switch DB
Swap SQLite for MySQL/Postgres by changing the connection in `app.py`.
