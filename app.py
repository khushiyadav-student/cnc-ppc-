
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI-Based Production Planning & Control",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM CSS - FIXED VISIBLE TEXT AND METRIC CARDS
# =========================================================

st.markdown("""
<style>
    /* Main application */
    .stApp {
        background-color: #F3F6FB;
        color: #172033 !important;
    }

    /* Main headings and text */
    .stApp h1, .stApp h2, .stApp h3,
    .stApp h4, .stApp p, .stApp label,
    .stApp span, .stApp li {
        color: #172033;
    }

    h1 {
        font-weight: 800 !important;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: #FFFFFF !important;
        border: 1px solid #D7E0EC !important;
        border-left: 5px solid #2563EB !important;
        border-radius: 12px !important;
        padding: 18px !important;
        box-shadow: 0 3px 10px rgba(20, 40, 80, 0.08) !important;
    }

    [data-testid="stMetric"] [data-testid="stMetricLabel"],
    [data-testid="stMetric"] [data-testid="stMetricLabel"] *,
    [data-testid="stMetric"] [data-testid="stMetricValue"],
    [data-testid="stMetric"] [data-testid="stMetricValue"] *,
    [data-testid="stMetric"] [data-testid="stMetricDelta"],
    [data-testid="stMetric"] [data-testid="stMetricDelta"] * {
        color: #111827 !important;
        -webkit-text-fill-color: #111827 !important;
        opacity: 1 !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 30px !important;
        font-weight: 800 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #E8EEF8 !important;
    }

    [data-testid="stSidebar"] * {
        color: #172033 !important;
    }

    /* Inputs */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stSelectbox div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #172033 !important;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        background-color: #FFFFFF !important;
    }

    /* Buttons */
    .stButton button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 600 !important;
    }

    .stButton button p {
        color: #FFFFFF !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #172033 !important;
    }

    /* Info boxes */
    [data-testid="stAlert"] {
        color: #172033 !important;
    }

    /* Section cards */
    .info-card {
        background: #FFFFFF;
        border: 1px solid #D7E0EC;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #64748B !important;
        padding: 20px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# DEMO DATA
# =========================================================

def initialize_data():

    if "jobs" not in st.session_state:
        st.session_state.jobs = pd.DataFrame([
            {
                "Job ID": "J001",
                "Part Name": "Shaft",
                "Quantity": 100,
                "Priority": "High",
                "Due Date": date.today() + timedelta(days=2),
                "Required Machine": "CNC Turning",
                "Estimated Hours": 5.0,
                "Status": "Pending"
            },
            {
                "Job ID": "J002",
                "Part Name": "Flange",
                "Quantity": 50,
                "Priority": "Medium",
                "Due Date": date.today() + timedelta(days=4),
                "Required Machine": "CNC Milling",
                "Estimated Hours": 4.0,
                "Status": "In Progress"
            },
            {
                "Job ID": "J003",
                "Part Name": "Gear",
                "Quantity": 75,
                "Priority": "High",
                "Due Date": date.today() + timedelta(days=1),
                "Required Machine": "CNC Milling",
                "Estimated Hours": 6.0,
                "Status": "Pending"
            },
            {
                "Job ID": "J004",
                "Part Name": "Bush",
                "Quantity": 200,
                "Priority": "Low",
                "Due Date": date.today() + timedelta(days=6),
                "Required Machine": "CNC Turning",
                "Estimated Hours": 3.0,
                "Status": "Completed"
            }
        ])

    if "machines" not in st.session_state:
        st.session_state.machines = pd.DataFrame([
            {
                "Machine ID": "M001",
                "Machine Name": "CNC Lathe 1",
                "Capability": "CNC Turning",
                "Available Hours": 8.0,
                "Hourly Rate": 500,
                "Status": "Available"
            },
            {
                "Machine ID": "M002",
                "Machine Name": "CNC Milling 1",
                "Capability": "CNC Milling",
                "Available Hours": 8.0,
                "Hourly Rate": 650,
                "Status": "Available"
            },
            {
                "Machine ID": "M003",
                "Machine Name": "CNC Lathe 2",
                "Capability": "CNC Turning",
                "Available Hours": 6.0,
                "Hourly Rate": 450,
                "Status": "Available"
            }
        ])

    if "operators" not in st.session_state:
        st.session_state.operators = pd.DataFrame([
            {
                "Operator ID": "O001",
                "Operator Name": "Rahul",
                "Skill": "CNC Turning",
                "Skill Level": "Expert",
                "Available Hours": 8.0
            },
            {
                "Operator ID": "O002",
                "Operator Name": "Amit",
                "Skill": "CNC Milling",
                "Skill Level": "Intermediate",
                "Available Hours": 8.0
            },
            {
                "Operator ID": "O003",
                "Operator Name": "Priya",
                "Skill": "CNC Turning",
                "Skill Level": "Intermediate",
                "Available Hours": 7.0
            }
        ])

    if "updates" not in st.session_state:
        st.session_state.updates = pd.DataFrame(columns=[
            "Date", "Job ID", "Produced Quantity",
            "Rejected Quantity", "Remarks"
        ])

    if "schedule" not in st.session_state:
        st.session_state.schedule = pd.DataFrame()


initialize_data()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_production_totals():
    jobs = st.session_state.jobs
    updates = st.session_state.updates

    target = int(jobs["Quantity"].sum()) if not jobs.empty else 0

    actual = (
        int(updates["Produced Quantity"].sum())
        if not updates.empty else 0
    )

    return target, actual


def get_achievement():
    target, actual = get_production_totals()

    if target == 0:
        return 0

    return min(round(actual / target * 100, 1), 1000)


def create_schedule():

    jobs = st.session_state.jobs.copy()
    machines = st.session_state.machines.copy()
    operators = st.session_state.operators.copy()

    if jobs.empty or machines.empty or operators.empty:
        return pd.DataFrame()

    jobs["Priority Rank"] = jobs["Priority"].map({
        "High": 1,
        "Medium": 2,
        "Low": 3
    }).fillna(4)

    jobs = jobs.sort_values(
        by=["Priority Rank", "Due Date"],
        ascending=[True, True]
    )

    machine_hours = {
        row["Machine ID"]: float(row["Available Hours"])
        for _, row in machines.iterrows()
    }

    operator_hours = {
        row["Operator ID"]: float(row["Available Hours"])
        for _, row in operators.iterrows()
    }

    schedule_rows = []

    for _, job in jobs.iterrows():

        if job["Status"] == "Completed":
            continue

        required_machine = job["Required Machine"]
        required_hours = float(job["Estimated Hours"])

        suitable_machines = machines[
            (machines["Capability"] == required_machine) &
            (machines["Status"] == "Available")
        ]

        suitable_operators = operators[
            (operators["Skill"] == required_machine)
        ]

        allocation_found = False

        for _, machine in suitable_machines.iterrows():

            machine_id = machine["Machine ID"]

            if machine_hours.get(machine_id, 0) < required_hours:
                continue

            for _, operator in suitable_operators.iterrows():

                operator_id = operator["Operator ID"]

                if operator_hours.get(operator_id, 0) < required_hours:
                    continue

                estimated_cost = (
                    required_hours * float(machine["Hourly Rate"])
                )

                schedule_rows.append({
                    "Job ID": job["Job ID"],
                    "Part Name": job["Part Name"],
                    "Machine": machine["Machine Name"],
                    "Operator": operator["Operator Name"],
                    "Allocated Hours": required_hours,
                    "Priority": job["Priority"],
                    "Estimated Machine Cost": estimated_cost,
                    "Allocation Status": "Allocated"
                })

                machine_hours[machine_id] -= required_hours
                operator_hours[operator_id] -= required_hours

                allocation_found = True
                break

            if allocation_found:
                break

        if not allocation_found:
            schedule_rows.append({
                "Job ID": job["Job ID"],
                "Part Name": job["Part Name"],
                "Machine": "Not Available",
                "Operator": "Not Available",
                "Allocated Hours": required_hours,
                "Priority": job["Priority"],
                "Estimated Machine Cost": 0,
                "Allocation Status": "Unallocated"
            })

    return pd.DataFrame(schedule_rows)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

st.sidebar.title("🏭 CNC PPC System")
st.sidebar.caption("AI-Based Production Planning & Control")

st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Job Management",
        "Machine Management",
        "Operator Skills",
        "Production Scheduling",
        "Production Updates",
        "Costing & Reports"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Project Prototype\n\n"
    "Mechanical Engineering\n"
    "Academic Year 2026–27"
)


# =========================================================
# 1. DASHBOARD
# =========================================================

if menu == "Dashboard":

    st.title("📊 Production Dashboard")
    st.write("Overview of job shop production and resource utilization.")

    jobs = st.session_state.jobs
    machines = st.session_state.machines
    operators = st.session_state.operators

    target, actual = get_production_totals()
    achievement = get_achievement()

    total_jobs = len(jobs)
    completed_jobs = (
        len(jobs[jobs["Status"] == "Completed"])
        if not jobs.empty else 0
    )
    active_jobs = (
        len(jobs[jobs["Status"] == "In Progress"])
        if not jobs.empty else 0
    )
    pending_jobs = (
        len(jobs[jobs["Status"] == "Pending"])
        if not jobs.empty else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Jobs", total_jobs)
    col2.metric("Production Target", f"{target:,} pcs")
    col3.metric("Actual Production", f"{actual:,} pcs")
    col4.metric("Achievement", f"{achievement}%")

    st.markdown("---")

    col5, col6, col7, col8 = st.columns(4)

    col5.metric("Completed Jobs", completed_jobs)
    col6.metric("Active Jobs", active_jobs)
    col7.metric("Pending Jobs", pending_jobs)
    col8.metric("Total Machines", len(machines))

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("Job Status Distribution")

        if not jobs.empty:
            status_data = (
                jobs["Status"]
                .value_counts()
                .reset_index()
            )
            status_data.columns = ["Status", "Count"]

            fig = px.pie(
                status_data,
                names="Status",
                values="Count",
                hole=0.45,
                title="Current Job Status"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No job data available.")

    with right:
        st.subheader("Production Target vs Actual")

        production_data = pd.DataFrame({
            "Category": ["Production"],
            "Target": [target],
            "Actual": [actual]
        })

        fig = px.bar(
            production_data,
            x="Category",
            y=["Target", "Actual"],
            barmode="group",
            title="Production Comparison"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.subheader("Machine Utilization")

    if not machines.empty:
        utilization = machines.copy()

        if not st.session_state.schedule.empty:
            allocated = (
                st.session_state.schedule[
                    st.session_state.schedule["Allocation Status"] == "Allocated"
                ]
                .groupby("Machine")["Allocated Hours"]
                .sum()
                .to_dict()
            )

            utilization["Allocated Hours"] = utilization[
                "Machine Name"
            ].map(allocated).fillna(0)

        else:
            utilization["Allocated Hours"] = 0

        utilization["Utilization (%)"] = (
            utilization["Allocated Hours"] /
            utilization["Available Hours"].replace(0, 1) * 100
        ).round(1)

        st.dataframe(
            utilization[
                ["Machine Name", "Capability", "Available Hours",
                 "Allocated Hours", "Utilization (%)", "Status"]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Current Job List")

    if not jobs.empty:
        st.dataframe(jobs, use_container_width=True, hide_index=True)
    else:
        st.info("No jobs added yet.")


# =========================================================
# 2. JOB MANAGEMENT
# =========================================================

elif menu == "Job Management":

    st.title("📋 Job Management")
    st.write("Add, view and manage customer production orders.")

    with st.expander("➕ Add New Job", expanded=True):

        with st.form("add_job_form"):

            c1, c2 = st.columns(2)

            with c1:
                job_id = st.text_input("Job ID")
                part_name = st.text_input("Part Name")
                quantity = st.number_input(
                    "Required Quantity",
                    min_value=1,
                    value=100
                )
                priority = st.selectbox(
                    "Priority",
                    ["High", "Medium", "Low"]
                )

            with c2:
                due_date = st.date_input(
                    "Due Date",
                    value=date.today() + timedelta(days=3)
                )

                required_machine = st.selectbox(
                    "Required Machine",
                    ["CNC Turning", "CNC Milling"]
                )

                estimated_hours = st.number_input(
                    "Estimated Processing Hours",
                    min_value=0.5,
                    value=4.0,
                    step=0.5
                )

            submitted = st.form_submit_button(
                "Add Job",
                use_container_width=True
            )

            if submitted:

                if not job_id.strip() or not part_name.strip():
                    st.error("Please enter Job ID and Part Name.")

                elif job_id in st.session_state.jobs["Job ID"].values:
                    st.error("This Job ID already exists.")

                else:
                    new_job = pd.DataFrame([{
                        "Job ID": job_id.strip(),
                        "Part Name": part_name.strip(),
                        "Quantity": quantity,
                        "Priority": priority,
                        "Due Date": due_date,
                        "Required Machine": required_machine,
                        "Estimated Hours": estimated_hours,
                        "Status": "Pending"
                    }])

                    st.session_state.jobs = pd.concat(
                        [st.session_state.jobs, new_job],
                        ignore_index=True
                    )

                    st.success("New job added successfully!")
                    st.rerun()

    st.markdown("---")
    st.subheader("All Production Jobs")

    st.dataframe(
        st.session_state.jobs,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Update Job Status")

    if not st.session_state.jobs.empty:

        selected_job = st.selectbox(
            "Select Job",
            st.session_state.jobs["Job ID"].tolist()
        )

        new_status = st.selectbox(
            "New Status",
            ["Pending", "In Progress", "Completed", "Delayed"]
        )

        if st.button("Update Job Status"):
            st.session_state.jobs.loc[
                st.session_state.jobs["Job ID"] == selected_job,
                "Status"
            ] = new_status

            st.success("Job status updated.")
            st.rerun()

        st.subheader("Delete Job")

        delete_job = st.selectbox(
            "Select Job to Delete",
            st.session_state.jobs["Job ID"].tolist(),
            key="delete_job_select"
        )

        if st.button("Delete Selected Job"):
            st.session_state.jobs = st.session_state.jobs[
                st.session_state.jobs["Job ID"] != delete_job
            ].reset_index(drop=True)

            st.success("Job deleted.")
            st.rerun()


# =========================================================
# 3. MACHINE MANAGEMENT
# =========================================================

elif menu == "Machine Management":

    st.title("⚙️ Machine Management")
    st.write("Manage CNC machine capability and availability.")

    with st.expander("➕ Add New Machine", expanded=True):

        with st.form("add_machine_form"):

            c1, c2 = st.columns(2)

            with c1:
                machine_id = st.text_input("Machine ID")
                machine_name = st.text_input("Machine Name")
                capability = st.selectbox(
                    "Machine Capability",
                    ["CNC Turning", "CNC Milling"]
                )

            with c2:
                available_hours = st.number_input(
                    "Available Hours per Day",
                    min_value=0.0,
                    max_value=24.0,
                    value=8.0
                )

                hourly_rate = st.number_input(
                    "Machine Hourly Rate (₹)",
                    min_value=0,
                    value=500
                )

                machine_status = st.selectbox(
                    "Machine Status",
                    ["Available", "Maintenance", "Breakdown"]
                )

            submitted = st.form_submit_button("Add Machine")

            if submitted:

                if not machine_id.strip() or not machine_name.strip():
                    st.error("Enter Machine ID and Machine Name.")

                elif machine_id in st.session_state.machines["Machine ID"].values:
                    st.error("Machine ID already exists.")

                else:
                    new_machine = pd.DataFrame([{
                        "Machine ID": machine_id.strip(),
                        "Machine Name": machine_name.strip(),
                        "Capability": capability,
                        "Available Hours": available_hours,
                        "Hourly Rate": hourly_rate,
                        "Status": machine_status
                    }])

                    st.session_state.machines = pd.concat(
                        [st.session_state.machines, new_machine],
                        ignore_index=True
                    )

                    st.success("Machine added successfully!")
                    st.rerun()

    st.markdown("---")
    st.subheader("Machine List")

    st.dataframe(
        st.session_state.machines,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Update Machine Status")

    if not st.session_state.machines.empty:

        selected_machine = st.selectbox(
            "Select Machine",
            st.session_state.machines["Machine ID"].tolist()
        )

        new_machine_status = st.selectbox(
            "Select Status",
            ["Available", "Maintenance", "Breakdown"]
        )

        if st.button("Update Machine"):
            st.session_state.machines.loc[
                st.session_state.machines["Machine ID"] == selected_machine,
                "Status"
            ] = new_machine_status

            st.success("Machine status updated.")
            st.rerun()


# =========================================================
# 4. OPERATOR SKILLS
# =========================================================

elif menu == "Operator Skills":

    st.title("👷 Operator Skill Matrix")
    st.write("Manage operator skills and production availability.")

    with st.expander("➕ Add New Operator", expanded=True):

        with st.form("add_operator_form"):

            c1, c2 = st.columns(2)

            with c1:
                operator_id = st.text_input("Operator ID")
                operator_name = st.text_input("Operator Name")
                skill = st.selectbox(
                    "Machine Skill",
                    ["CNC Turning", "CNC Milling"]
                )

            with c2:
                skill_level = st.selectbox(
                    "Skill Level",
                    ["Beginner", "Intermediate", "Expert"]
                )

                operator_hours = st.number_input(
                    "Available Working Hours",
                    min_value=0.0,
                    max_value=24.0,
                    value=8.0
                )

            submitted = st.form_submit_button("Add Operator")

            if submitted:

                if not operator_id.strip() or not operator_name.strip():
                    st.error("Enter Operator ID and Name.")

                elif operator_id in st.session_state.operators["Operator ID"].values:
                    st.error("Operator ID already exists.")

                else:
                    new_operator = pd.DataFrame([{
                        "Operator ID": operator_id.strip(),
                        "Operator Name": operator_name.strip(),
                        "Skill": skill,
                        "Skill Level": skill_level,
                        "Available Hours": operator_hours
                    }])

                    st.session_state.operators = pd.concat(
                        [st.session_state.operators, new_operator],
                        ignore_index=True
                    )

                    st.success("Operator added successfully!")
                    st.rerun()

    st.markdown("---")
    st.subheader("Operator Skill Matrix")

    st.dataframe(
        st.session_state.operators,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# 5. PRODUCTION SCHEDULING
# =========================================================

elif menu == "Production Scheduling":

    st.title("🤖 Production Scheduling & Optimization")
    st.write(
        "Generate a suggested job-machine-operator allocation "
        "using a transparent rule-based scheduling approach."
    )

    st.info(
        "Prototype note: This is a rule-based scheduling heuristic, "
        "not a trained AI model or a validated mathematical optimizer."
    )

    st.subheader("Available Resources")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Jobs", len(st.session_state.jobs))
    c2.metric("Machines", len(st.session_state.machines))
    c3.metric("Operators", len(st.session_state.operators))

    if st.button("⚡ Generate Production Schedule", use_container_width=True):

        schedule = create_schedule()
        st.session_state.schedule = schedule

        if schedule.empty:
            st.warning("No schedule could be generated. Check your input data.")
        else:
            st.success("Suggested schedule generated successfully!")

    st.markdown("---")
    st.subheader("Suggested Production Schedule")

    if not st.session_state.schedule.empty:

        st.dataframe(
            st.session_state.schedule,
            use_container_width=True,
            hide_index=True
        )

        allocated_count = len(
            st.session_state.schedule[
                st.session_state.schedule["Allocation Status"] == "Allocated"
            ]
        )

        unallocated_count = len(
            st.session_state.schedule[
                st.session_state.schedule["Allocation Status"] == "Unallocated"
            ]
        )

        c1, c2 = st.columns(2)
        c1.metric("Allocated Jobs", allocated_count)
        c2.metric("Unallocated Jobs", unallocated_count)

        csv_data = st.session_state.schedule.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Production Schedule",
            data=csv_data,
            file_name="production_schedule.csv",
            mime="text/csv"
        )

    else:
        st.info("Click Generate Production Schedule to create a suggested allocation.")


# =========================================================
# 6. PRODUCTION UPDATES
# =========================================================

elif menu == "Production Updates":

    st.title("📈 Production Monitoring & Updates")
    st.write("Enter daily production progress and rejection details.")

    jobs = st.session_state.jobs

    if not jobs.empty:

        with st.form("production_update_form"):

            selected_job = st.selectbox(
                "Select Job ID",
                jobs["Job ID"].tolist()
            )

            production_date = st.date_input(
                "Production Date",
                value=date.today()
            )

            produced_quantity = st.number_input(
                "Produced Quantity",
                min_value=0,
                value=0
            )

            rejected_quantity = st.number_input(
                "Rejected Quantity",
                min_value=0,
                value=0
            )

            remarks = st.text_area("Remarks")

            submitted = st.form_submit_button(
                "Save Production Update",
                use_container_width=True
            )

            if submitted:

                update = pd.DataFrame([{
                    "Date": production_date,
                    "Job ID": selected_job,
                    "Produced Quantity": produced_quantity,
                    "Rejected Quantity": rejected_quantity,
                    "Remarks": remarks
                }])

                st.session_state.updates = pd.concat(
                    [st.session_state.updates, update],
                    ignore_index=True
                )

                st.success("Production update saved!")
                st.rerun()

    else:
        st.warning("Add jobs before entering production updates.")

    st.markdown("---")
    st.subheader("Production Update History")

    updates = st.session_state.updates

    if not updates.empty:

        st.dataframe(
            updates,
            use_container_width=True,
            hide_index=True
        )

        total_produced = int(updates["Produced Quantity"].sum())
        total_rejected = int(updates["Rejected Quantity"].sum())

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Produced", f"{total_produced:,}")
        c2.metric("Total Rejected", f"{total_rejected:,}")

        rejection_rate = (
            total_rejected / (total_produced + total_rejected) * 100
            if total_produced + total_rejected > 0 else 0
        )

        c3.metric("Rejection Rate", f"{rejection_rate:.1f}%")

        daily = (
            updates.groupby("Date")["Produced Quantity"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            daily,
            x="Date",
            y="Produced Quantity",
            markers=True,
            title="Daily Production Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No production updates entered yet.")


# =========================================================
# 7. COSTING & REPORTS
# =========================================================

elif menu == "Costing & Reports":

    st.title("💰 Costing & Reports")
    st.write("Review estimated machine costs and production reports.")

    jobs = st.session_state.jobs
    machines = st.session_state.machines
    schedule = st.session_state.schedule
    updates = st.session_state.updates

    st.subheader("Estimated Machine Cost")

    if not schedule.empty:

        total_machine_cost = float(
            schedule["Estimated Machine Cost"].sum()
        )

        st.metric(
            "Total Estimated Machine Cost",
            f"₹ {total_machine_cost:,.2f}"
        )

        st.dataframe(
            schedule[
                ["Job ID", "Part Name", "Machine",
                 "Allocated Hours", "Estimated Machine Cost",
                 "Allocation Status"]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Generate a production schedule first to calculate "
            "estimated machine costs."
        )

    st.markdown("---")
    st.subheader("Production Summary")

    target, actual = get_production_totals()

    rejected = (
        int(updates["Rejected Quantity"].sum())
        if not updates.empty else 0
    )

    report_data = pd.DataFrame([
        {"Metric": "Total Jobs", "Value": len(jobs)},
        {"Metric": "Production Target", "Value": target},
        {"Metric": "Actual Production", "Value": actual},
        {"Metric": "Rejected Quantity", "Value": rejected},
        {
            "Metric": "Completed Jobs",
            "Value": len(jobs[jobs["Status"] == "Completed"])
        },
        {"Metric": "Total Machines", "Value": len(machines)},
        {"Metric": "Total Operators", "Value": len(st.session_state.operators)}
    ])

    st.dataframe(
        report_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.subheader("Download Reports")

    col1, col2 = st.columns(2)

    with col1:
        jobs_csv = jobs.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Job Report",
            data=jobs_csv,
            file_name="job_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        updates_csv = updates.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Production Report",
            data=updates_csv,
            file_name="production_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    if not schedule.empty:
        st.download_button(
            "⬇️ Download Cost & Schedule Report",
            data=schedule.to_csv(index=False).encode("utf-8"),
            file_name="cost_schedule_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.caption(
        "Cost limitation: Current estimate includes machine-hour cost only. "
        "Labour, tooling, material, electricity and overhead costs are not included."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div class="footer">
    AI-Based Production Planning and Control System for CNC Job Shops
    <br>
    B.Tech Mechanical Engineering | Academic Year 2026–27
    <br>
    Project Prototype
</div>
""", unsafe_allow_html=True)
