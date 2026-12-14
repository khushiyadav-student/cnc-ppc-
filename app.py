
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

st.set_page_config(page_title="CNC Production Planning & Control", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background:#f5f7fb; padding:14px; border-radius:12px; border:1px solid #e7eaf0;}
div[data-testid="stDataFrame"] {border-radius:10px;}
</style>
""", unsafe_allow_html=True)

def seed_data():
    today = date.today()
    jobs = pd.DataFrame([
        ["J-101","Shaft",120,"High",today + timedelta(days=2), "Turning",2.0, "Pending",0],
        ["J-102","Flange",80,"Medium",today + timedelta(days=4), "Milling",1.5, "In Progress",25],
        ["J-103","Bracket",150,"High",today + timedelta(days=3), "Drilling",1.0, "Pending",0],
        ["J-104","Housing",40,"Low",today + timedelta(days=7), "Milling",3.0, "Completed",100],
        ["J-105","Bush",200,"Medium",today + timedelta(days=5), "Turning",0.8, "Pending",0],
    ], columns=["Job ID","Part Name","Quantity","Priority","Due Date","Required Process","Hours/Unit","Status","Progress %"])
    machines = pd.DataFrame([
        ["CNC-T01","Turning",8,500,True],["CNC-T02","Turning",6,450,True],
        ["CNC-M01","Milling",8,650,True],["CNC-D01","Drilling",7,350,True],
        ["CNC-M02","Milling",0,600,False],
    ], columns=["Machine ID","Capability","Available Hours/Day","Cost/Hour (₹)","Available"])
    operators = pd.DataFrame([
        ["OP-01","Amit","Turning",4,True],["OP-02","Riya","Milling",5,True],
        ["OP-03","Karan","Drilling",3,True],["OP-04","Neha","Turning",5,True],
        ["OP-05","Imran","Milling",2,False],
    ], columns=["Operator ID","Name","Skill","Skill Level (1-5)","Available"])
    updates = pd.DataFrame(columns=["Date","Job ID","Produced Quantity","Remarks"])
    return jobs, machines, operators, updates

if "jobs" not in st.session_state:
    st.session_state.jobs, st.session_state.machines, st.session_state.operators, st.session_state.updates = seed_data()
if "schedule" not in st.session_state:
    st.session_state.schedule = pd.DataFrame()

jobs = st.session_state.jobs
machines = st.session_state.machines
operators = st.session_state.operators

st.sidebar.title("⚙️ CNC PPC")
st.sidebar.caption("AI-Based Production Planning & Control")
page = st.sidebar.radio("Navigation", ["Dashboard","Job Management","Machine Management","Operator Skills","Production Scheduling","Production Updates","Costing & Reports"])
st.sidebar.divider()
st.sidebar.caption("Academic project prototype • Demo data")

def header(title, subtitle):
    st.title(title)
    st.caption(subtitle)

if page == "Dashboard":
    header("Production Dashboard", "Live view of job progress, capacity and resource utilization (based on entered demo data).")
    total = len(jobs)
    active = int(jobs["Status"].isin(["Pending","In Progress"]).sum())
    delayed = int(((pd.to_datetime(jobs["Due Date"]).dt.date < date.today()) & (jobs["Status"] != "Completed")).sum())
    target = int(jobs["Quantity"].sum())
    actual = int((jobs["Quantity"] * jobs["Progress %"] / 100).sum())
    c = st.columns(5)
    c[0].metric("Total Jobs", total)
    c[1].metric("Active Jobs", active)
    c[2].metric("Delayed Jobs", delayed)
    c[3].metric("Production Target", f"{target:,}")
    c[4].metric("Actual Produced", f"{actual:,.0f}")
    left,right = st.columns(2)
    with left:
        st.subheader("Target vs Actual by Job")
        chart = jobs[["Job ID","Quantity","Progress %"]].copy()
        chart["Actual"] = chart["Quantity"] * chart["Progress %"] / 100
        chart = chart.melt(id_vars="Job ID", value_vars=["Quantity","Actual"], var_name="Metric", value_name="Units")
        st.plotly_chart(px.bar(chart, x="Job ID", y="Units", color="Metric", barmode="group"), use_container_width=True)
    with right:
        st.subheader("Job Status")
        st.plotly_chart(px.pie(jobs, names="Status", hole=.55), use_container_width=True)
    a,b = st.columns(2)
    with a:
        st.subheader("Machine Utilization")
        m = machines.copy()
        m["Utilization %"] = ((8-m["Available Hours/Day"]).clip(lower=0)/8*100).where(m["Available"],0)
        st.plotly_chart(px.bar(m, x="Machine ID", y="Utilization %", color="Capability", range_y=[0,100]), use_container_width=True)
    with b:
        st.subheader("Manpower Availability")
        st.metric("Available Operators", int(operators["Available"].sum()), f"of {len(operators)} total")
        st.dataframe(operators[["Operator ID","Name","Skill","Skill Level (1-5)","Available"]], use_container_width=True, hide_index=True)
    st.subheader("Current Job Register")
    st.dataframe(jobs, use_container_width=True, hide_index=True)

elif page == "Job Management":
    header("Job Management", "Create, maintain and export customer production jobs.")
    with st.form("new_job", clear_on_submit=True):
        st.subheader("Add a Job")
        x = st.columns(4)
        jid = x[0].text_input("Job ID")
        part = x[1].text_input("Part Name")
        qty = x[2].number_input("Quantity", min_value=1, value=50)
        priority = x[3].selectbox("Priority", ["High","Medium","Low"])
        y = st.columns(4)
        due = y[0].date_input("Due Date", value=date.today()+timedelta(days=5))
        process = y[1].selectbox("Required Process", sorted(machines["Capability"].dropna().unique().tolist()))
        hours = y[2].number_input("Processing Hours / Unit", min_value=.1, value=1.0, step=.1)
        status = y[3].selectbox("Status", ["Pending","In Progress","Completed"])
        submitted = st.form_submit_button("Add Job", type="primary")
        if submitted:
            if not jid.strip() or not part.strip():
                st.error("Job ID and Part Name are required.")
            elif jid in jobs["Job ID"].astype(str).values:
                st.error("This Job ID already exists.")
            else:
                row = pd.DataFrame([[jid,part,qty,priority,due,process,hours,status,100 if status=="Completed" else 0]], columns=jobs.columns)
                st.session_state.jobs = pd.concat([jobs,row], ignore_index=True)
                st.success("Job added.")
                st.rerun()
    st.subheader("Edit Job Register")
    edited = st.data_editor(st.session_state.jobs, use_container_width=True, hide_index=True, num_rows="dynamic", key="jobs_editor")
    if st.button("Save Job Changes"):
        st.session_state.jobs = edited
        st.success("Job register saved.")
        st.rerun()
    st.download_button("Download Jobs CSV", st.session_state.jobs.to_csv(index=False), "jobs.csv", "text/csv")

elif page == "Machine Management":
    header("Machine Capability & Availability", "Maintain machine process capability, daily available hours and hourly operating cost.")
    edited = st.data_editor(st.session_state.machines, use_container_width=True, hide_index=True, num_rows="dynamic", key="machines_editor")
    if st.button("Save Machine Changes"):
        st.session_state.machines = edited
        st.success("Machine data saved.")
        st.rerun()
    st.download_button("Download Machine CSV", st.session_state.machines.to_csv(index=False), "machines.csv", "text/csv")

elif page == "Operator Skills":
    header("Operator Skill Matrix", "Record operator process skills, skill level and availability.")
    edited = st.data_editor(st.session_state.operators, use_container_width=True, hide_index=True, num_rows="dynamic", key="operators_editor")
    if st.button("Save Operator Changes"):
        st.session_state.operators = edited
        st.success("Operator data saved.")
        st.rerun()
    st.download_button("Download Operator CSV", st.session_state.operators.to_csv(index=False), "operators.csv", "text/csv")

elif page == "Production Scheduling":
    header("Operator Allocation & Production Scheduling", "Transparent rule-based allocation using process capability, availability, priority and due date.")
    st.info("Prototype scheduling heuristic: this is not a trained AI model or a mathematical optimizer. It assigns each job to the first available compatible machine and a skilled available operator.")
    if st.button("Generate Production Schedule", type="primary"):
        remaining = {str(r["Machine ID"]): float(r["Available Hours/Day"]) for _,r in machines.iterrows() if bool(r["Available"])}
        rows=[]
        op_used=set()
        priority_rank={"High":0,"Medium":1,"Low":2}
        ordered=jobs.sort_values(by=["Priority","Due Date"], key=lambda col: col.map(priority_rank) if col.name=="Priority" else col)
        for _,j in ordered.iterrows():
            need=str(j["Required Process"])
            candidates=machines[(machines["Capability"]==need) & (machines["Available"]==True)]
            op_candidates=operators[(operators["Skill"]==need) & (operators["Available"]==True)].sort_values("Skill Level (1-5)",ascending=False)
            machine=None
            for _,m in candidates.iterrows():
                if remaining.get(str(m["Machine ID"]),0)>0:
                    machine=m
                    break
            operator=None
            for _,o in op_candidates.iterrows():
                if str(o["Operator ID"]) not in op_used:
                    operator=o
                    break
            if machine is None or operator is None:
                rows.append([j["Job ID"],need,"Not allocated","Not allocated",float(j["Quantity"])*float(j["Hours/Unit"]),"Resource unavailable"])
            else:
                required=float(j["Quantity"])*float(j["Hours/Unit"])
                allocated=min(required,remaining[str(machine["Machine ID"])])
                remaining[str(machine["Machine ID"])]-=allocated
                op_used.add(str(operator["Operator ID"]))
                rows.append([j["Job ID"],need,machine["Machine ID"],operator["Name"],required,"Allocated" if allocated>=required else f"Partial: {allocated:.1f} h"])
        st.session_state.schedule=pd.DataFrame(rows,columns=["Job ID","Process","Machine","Operator","Required Hours","Allocation Status"])
    if not st.session_state.schedule.empty:
        st.subheader("Generated Schedule")
        st.dataframe(st.session_state.schedule,use_container_width=True,hide_index=True)
        st.download_button("Download Schedule CSV",st.session_state.schedule.to_csv(index=False),"production_schedule.csv","text/csv")
    else:
        st.caption("Generate a schedule to view machine and operator allocation.")

elif page == "Production Updates":
    header("Production Progress Updates", "Enter completed quantities to update job progress and dashboard actual production.")
    with st.form("production_update", clear_on_submit=True):
        ids=jobs["Job ID"].astype(str).tolist()
        jid=st.selectbox("Job ID",ids)
        qty=st.number_input("Produced Quantity in this update",min_value=1,value=10)
        remarks=st.text_input("Remarks / downtime reason (optional)")
        save=st.form_submit_button("Save Production Update",type="primary")
        if save:
            idx=st.session_state.jobs.index[st.session_state.jobs["Job ID"].astype(str)==jid][0]
            old=float(st.session_state.jobs.at[idx,"Quantity"])*float(st.session_state.jobs.at[idx,"Progress %"])/100
            new=min(float(st.session_state.jobs.at[idx,"Quantity"]),old+qty)
            st.session_state.jobs.at[idx,"Progress %"]=round(new/float(st.session_state.jobs.at[idx,"Quantity"])*100,1)
            st.session_state.jobs.at[idx,"Status"]="Completed" if new>=float(st.session_state.jobs.at[idx,"Quantity"]) else "In Progress"
            rec=pd.DataFrame([[date.today(),jid,qty,remarks]],columns=st.session_state.updates.columns)
            st.session_state.updates=pd.concat([st.session_state.updates,rec],ignore_index=True)
            st.success("Production update saved.")
    st.subheader("Update History")
    st.dataframe(st.session_state.updates,use_container_width=True,hide_index=True)
    if not st.session_state.updates.empty:
        st.download_button("Download Update History CSV",st.session_state.updates.to_csv(index=False),"production_updates.csv","text/csv")

elif page == "Costing & Reports":
    header("Costing & Reports", "Estimate machine-hour cost and export project records.")
    if st.session_state.schedule.empty:
        st.warning("Generate a production schedule first. Costing is calculated for allocated machine hours only.")
    else:
        cost_rows=[]
        for _,s in st.session_state.schedule.iterrows():
            m=machines[machines["Machine ID"].astype(str)==str(s["Machine"])]
            if len(m) and str(s["Allocation Status"]).startswith(("Allocated","Partial")):
                hrs=float(s["Required Hours"])
                rate=float(m.iloc[0]["Cost/Hour (₹)"])
                cost_rows.append([s["Job ID"],s["Machine"],hrs,rate,hrs*rate])
        costs=pd.DataFrame(cost_rows,columns=["Job ID","Machine","Estimated Hours","Rate (₹/hour)","Estimated Cost (₹)"])
        if not costs.empty:
            st.metric("Estimated Scheduled Cost",f"₹{costs['Estimated Cost (₹)'].sum():,.2f}")
            st.dataframe(costs,use_container_width=True,hide_index=True)
            st.download_button("Download Costing CSV",costs.to_csv(index=False),"costing_report.csv","text/csv")
    st.subheader("Export Project Data")
    for label,key,filename in [("Jobs","jobs","jobs_report.csv"),("Machines","machines","machine_report.csv"),("Operators","operators","operator_report.csv")]:
        st.download_button(f"Download {label} Report",st.session_state[key].to_csv(index=False),filename,"text/csv")
    st.caption("Cost is an estimate based on entered machine hourly rates and planned hours. It excludes labour, tooling, setup, overhead, scrap and energy unless entered into the rate.")

st.sidebar.divider()
st.sidebar.caption("CNC PPC Prototype | Data remains in this browser session only.")
