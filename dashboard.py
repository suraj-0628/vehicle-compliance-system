
import streamlit as st
import sqlite3
import pandas as pd

DB_NAME = "vehicles.db"

st.set_page_config(page_title="Vehicle Compliance", layout="wide")

st.title("🚦 Vehicle Compliance Dashboard")

# -------------------------------
# Load Data
# -------------------------------
def load_data():
    conn = sqlite3.connect(DB_NAME)

    vehicles = pd.read_sql("SELECT * FROM vehicles", conn)
    violations = pd.read_sql("SELECT * FROM violations", conn)

    conn.close()

    return vehicles, violations


vehicles, violations = load_data()

# -------------------------------
# Metrics
# -------------------------------
st.subheader("📊 Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Total Vehicles", len(vehicles))
col2.metric("Total Violations", len(violations))

revoked = vehicles[vehicles["license_status"] == "REVOKED"]
col3.metric("Revoked Licenses", len(revoked))

# -------------------------------
# Vehicle Table
# -------------------------------
st.subheader("🚗 Vehicles")

if not vehicles.empty:
    st.dataframe(vehicles, use_container_width=True)
else:
    st.info("No vehicle data available")

# -------------------------------
# Violations Table
# -------------------------------
st.subheader("⚠️ Violations")

if not violations.empty:
    st.dataframe(violations, use_container_width=True)
else:
    st.info("No violations recorded")

# -------------------------------
# Refresh Button
# -------------------------------
st.button("🔄 Refresh")
