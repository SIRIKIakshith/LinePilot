import streamlit as st
from queue_manager import QueueManager, PRIORITIES

st.set_page_config(page_title="LinePilot", page_icon="🎟️", layout="wide")

manager = QueueManager()

st.title("🎟️ LinePilot - Queue Management System")

# ---------- Sidebar: add customer ----------
with st.sidebar:
    st.header("Add Customer")
    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Customer name")
        priority = st.selectbox("Priority", PRIORITIES)
        submitted = st.form_submit_button("Get Token")
    if submitted:
        try:
            c = manager.add_customer(name, priority)
            st.success(f"Welcome, {c['name']}! Token: {c['token']} ({c['priority']})")
        except ValueError as e:
            st.error(str(e))

# ---------- Main area ----------
left, right = st.columns(2)

with left:
    st.subheader("Now Serving")
    serving = manager.get_serving()
    if serving:
        st.info(f"{serving['token']} - {serving['name']} ({serving['priority']})")
    else:
        st.write("Counter is free.")

    col1, col2 = st.columns(2)
    if col1.button("Call Next", use_container_width=True):
        try:
            manager.call_next()
            st.rerun()
        except RuntimeError as e:
            st.warning(str(e))
    if col2.button("Complete Service", use_container_width=True):
        try:
            manager.complete_service()
            st.rerun()
        except RuntimeError as e:
            st.warning(str(e))

with right:
    st.subheader("Waiting Queue")
    waiting = manager.get_waiting()
    if waiting:
        st.table(
            [
                {
                    "Position": i,
                    "Token": c["token"],
                    "Name": c["name"],
                    "Priority": c["priority"],
                }
                for i, c in enumerate(waiting, start=1)
            ]
        )
    else:
        st.write("No customers waiting.")

# ---------- Statistics ----------
st.divider()
st.subheader("Statistics")
stats = manager.get_stats()
if stats:
    m1, m2, m3 = st.columns(3)
    m1.metric("Customers served", stats["served"])
    m2.metric("Avg waiting time (s)", f"{stats['avg_wait_seconds']:.1f}")
    m3.metric("Avg service time (s)", f"{stats['avg_service_seconds']:.1f}")
else:
    st.write("No completed services yet.")