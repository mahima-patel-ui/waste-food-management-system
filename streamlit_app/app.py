
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "../db/food_waste.db")



@st.cache_resource
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def run_query(query, params=None):
    conn = get_conn()
    return pd.read_sql_query(query, conn, params=params) if params else pd.read_sql_query(query, conn)

def exec_query(query, params=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params or ())
    conn.commit()

st.set_page_config(page_title="Local Food Wastage Management System", layout="wide")
st.title("Local Food Wastage Management System")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Browse & Filter", "CRUD", "Analytics", "Contacts", "About"])

with tab1:
    st.subheader("Browse Listings")
    cities = ["-- All --"] + sorted(run_query("SELECT DISTINCT COALESCE(Location,'') AS Location FROM Food_Listings")["Location"].dropna().astype(str).tolist())
    ftypes = ["-- All --"] + sorted(run_query("SELECT DISTINCT COALESCE(Food_Type,'') AS Food_Type FROM Food_Listings")["Food_Type"].dropna().astype(str).tolist())
    mtypes = ["-- All --"] + sorted(run_query("SELECT DISTINCT COALESCE(Meal_Type,'') AS Meal_Type FROM Food_Listings")["Meal_Type"].dropna().astype(str).tolist())

    city = st.selectbox("City", cities)
    ftype = st.selectbox("Food Type", ftypes)
    mtype = st.selectbox("Meal Type", mtypes)

    q = "SELECT * FROM Food_Listings WHERE 1=1"
    params = {}
    if city != "-- All --":
        q += " AND Location = :city"; params["city"] = city
    if ftype != "-- All --":
        q += " AND Food_Type = :ft"; params["ft"] = ftype
    if mtype != "-- All --":
        q += " AND Meal_Type = :mt"; params["mt"] = mtype
    st.dataframe(run_query(q, params if params else None), use_container_width=True)

with tab2:
    st.subheader("CRUD Operations")
    add, update, delete = st.tabs(["Add Listing", "Update Quantity", "Delete Listing"])

    with add:
        with st.form("add_form"):
            food_name = st.text_input("Food Name")
            qty = st.number_input("Quantity", min_value=1, step=1)
            expiry = st.date_input("Expiry Date", value=date.today())
            provider_id = st.number_input("Provider ID", min_value=1, step=1)
            provider_type = st.text_input("Provider Type")
            location = st.text_input("Location (City)")
            food_type = st.selectbox("Food Type", ["Vegetarian","Non-Vegetarian","Vegan","Other"])
            meal_type = st.selectbox("Meal Type", ["Breakfast","Lunch","Dinner","Snacks"])
            if st.form_submit_button("Add"):
                exec_query(
                    "INSERT INTO Food_Listings (Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type) VALUES (?,?,?,?,?,?,?,?)",
                    (food_name, int(qty), str(expiry), int(provider_id), provider_type, location, food_type, meal_type)
                )
                st.success("Listing added.")

    with update:
        with st.form("upd_form"):
            fid = st.number_input("Food_ID", min_value=1, step=1)
            new_qty = st.number_input("New Quantity", min_value=0, step=1)
            if st.form_submit_button("Update"):
                exec_query("UPDATE Food_Listings SET Quantity=? WHERE Food_ID=?", (int(new_qty), int(fid)))
                st.success("Quantity updated.")

    with delete:
        with st.form("del_form"):
            fid_del = st.number_input("Food_ID to delete", min_value=1, step=1)
            if st.form_submit_button("Delete"):
                exec_query("DELETE FROM Food_Listings WHERE Food_ID=?", (int(fid_del),))
                st.warning("Listing deleted.")

with tab3:
    st.subheader("Analytics (15+ SQL)")
    # Load precomputed CSVs if present
    import glob, os
    result_files = sorted(glob.glob(r"/mnt/data/LocalFoodWastageSystem/sql_results/*.csv"))
    choice = st.selectbox("View precomputed results", ["-- Select --"] + result_files)
    if choice and choice != "-- Select --":
        st.dataframe(pd.read_csv(choice), use_container_width=True)

    st.markdown("#### Live Queries")
    q1 = st.checkbox("Providers & Receivers by City")
    if q1:
        st.dataframe(run_query("""
        SELECT p.City AS City,
               COUNT(DISTINCT p.Provider_ID) AS providers,
               COUNT(DISTINCT r.Receiver_ID) AS receivers
        FROM Providers p
        LEFT JOIN Receivers r ON r.City = p.City
        GROUP BY p.City
        ORDER BY providers DESC, receivers DESC;
        """))

    q10 = st.checkbox("Claims Status Percentage")
    if q10:
        st.dataframe(run_query("""
        WITH totals AS (SELECT COUNT(*) AS total FROM Claims),
        counts AS (SELECT Status, COUNT(*) AS cnt FROM Claims GROUP BY Status)
        SELECT c.Status, c.cnt AS count, ROUND(100.0 * c.cnt / t.total, 2) AS percentage
        FROM counts c CROSS JOIN totals t ORDER BY percentage DESC;
        """))

with tab4:
    st.subheader("Contacts")
    cities = ["-- Any --"] + sorted(run_query("SELECT DISTINCT City FROM Providers WHERE City IS NOT NULL")["City"].astype(str).tolist())
    c_city = st.selectbox("City", cities)
    q = "SELECT Name, Type, Address, City, Contact FROM Providers"
    params = None
    if c_city != "-- Any --":
        q += " WHERE City = :city"; params = {"city": c_city}
    st.dataframe(run_query(q, params), use_container_width=True)

with tab5:
    st.write("This app connects surplus food providers to receivers, reduces waste, and offers filtering, CRUD, and SQL analytics.")
    st.caption("Built with Streamlit + SQLite.")
