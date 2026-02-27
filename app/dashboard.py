import streamlit as st
import json
import os
import time

STATUS_FILE = "../system_status.json"

st.set_page_config(layout="wide")
st.title("Metal Defect & Diameter Inspection Dashboard")

while True:
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE,"r") as f:
            data = json.load(f)

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Side Camera Defect", data["defect_side"])
            st.metric("Side Diameter Wrong", data["wrong_side"])

        with col2:
            st.metric("Top Camera Defect", data["defect_top"])
            st.metric("Top Diameter Wrong", data["wrong_top"])

        if data["alert"]:
            st.error("ALERT ACTIVE")
        else:
            st.success("System Normal")

        st.caption("Last Update: " + data["timestamp"])

    else:
        st.warning("Waiting for system data...")

    time.sleep(1)
    st.experimental_rerun()