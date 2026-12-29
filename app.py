"""ServiceOps AI: a Streamlit customer delivery workbench."""
import os, uuid
import pandas as pd
import streamlit as st
from ui.client import ServiceClient, ApiError

st.set_page_config(page_title="ServiceOps AI | Day 8 Workbench",page_icon="🛡️",layout="wide",initial_sidebar_state="expanded")
st.markdown("""
<style>
:root{--ink:#17243b;--muted:#64748b;--line:#e5eaf3;--brand:#4057a8;--brand2:#6257c8}
.block-container{padding-top:1.65rem;padding-bottom:3rem;max-width:1480px}
[data-testid="stAppViewContainer"]{background:linear-gradient(180deg,#f7f9fd 0%,#ffffff 340px)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#14223b 0%,#1d3154 100%)}
[data-testid="stSidebar"] *{color:#f5f7fd}
[data-testid="stSidebar"] [data-baseweb="select"] *{color:#14223b}
[data-testid="stSidebar"] input{color:#14223b}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:7px 10px;border-radius:9px}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#ffffff18}
[data-testid="stMetric"]{border:1px solid var(--line);border-radius:14px;background:#fff;padding:1rem 1.1rem;box-shadow:0 4px 16px #243b6410;min-height:112px}
[data-testid="stMetricLabel"]{color:#64748b;font-weight:600}
[data-testid="stMetricValue"]{font-weight:750;color:#243d79}
.stButton>button,.stFormSubmitButton>button{border-radius:10px;min-height:2.55rem;font-weight:650;border:1px solid #dce3ef;transition:all .15s ease}
.stButton>button:hover,.stFormSubmitButton>button:hover{border-color:#6478c4;box-shadow:0 4px 12px #4057a81c;transform:translateY(-1px)}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:linear-gradient(100deg,#4057a8,#6257c8);border:0;color:white}
.hero{background:radial-gradient(circle at 88% 10%,#7774df55,transparent 30%),linear-gradient(115deg,#14243f 0%,#293f70 55%,#5148a8 100%);color:white;padding:30px 34px;border-radius:18px;margin:0 0 24px;box-shadow:0 12px 30px #233a681c}
.hero h1{font-size:2.15rem;color:white;margin:0;padding:0;font-weight:760;letter-spacing:-.035em}
.hero p{color:#e4eaff;margin:9px 0 0;font-size:1rem}
.smallcaps{font-size:.74rem;letter-spacing:.14em;text-transform:uppercase;font-weight:750;color:#bdc9ff;margin-bottom:7px}
h2,h3{color:#1d2c49;letter-spacing:-.02em}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:12px;background:#fff}
hr{border-color:#e8edf5}
@media(max-width:700px){.hero{padding:23px 20px}.hero h1{font-size:1.7rem}.block-container{padding-left:1rem;padding-right:1rem}}
</style>
""",unsafe_allow_html=True)

ACCOUNTS={
    "Asha Rao | IT requester":"employee_it", "Ravi Kumar | IT approver":"approver_it",
    "Vikram Shah | Finance requester":"employee_fin","Neha Singh | Finance approver":"approver_fin",
    "Meera Das | HR requester":"employee_hr", "Anil Das | HR approver":"approver_hr",
    "Arjun Rao | Operations requester":"employee_ops", "Priya Sharma | Operations approver":"approver_ops"
}
INTENTS={"Production VPN access":"VPN_ACCESS","Device remediation":"DEVICE_REMEDIATION",
         "Hardware replacement":"HARDWARE_REPLACEMENT","Software access review":"SOFTWARE_ACCESS",
         "Report an incident":"INCIDENT",
         "Facility maintenance":"FACILITY_MAINTENANCE",
         "Infrastructure support":"INFRASTRUCTURE_SUPPORT",
         "Equipment request":"EQUIPMENT_REQUEST",
         "Operations incident":"OPERATIONS_INCIDENT"}

def show_error(e):
    text=f"{e.message}"+(f" (HTTP {e.status})" if e.status else "")
    (st.warning if e.status in (400,403,404,409,422) else st.error)(text)
    if e.trace: st.caption("Support trace: "+e.trace)

def get(path):
    try: return client.get(path)
    except ApiError as e: show_error(e);return None

def hero(title,sub):
    st.markdown(f'<div class="hero"><div class="smallcaps">ServiceOps AI · Day 8 integration lab</div><h1>{title}</h1><p>{sub}</p></div>',unsafe_allow_html=True)

def proposal_card(p):
    payload=p["payload"]; req=payload["request"]
    a,b=st.columns(2)
    a.metric("Request status",p["status"]);b.metric("Priority",req["priority"])
    st.write(f"**Action:** {req['intent'].replace('_',' ').title()} · {payload['execution'].replace('_',' ').title()}")
    st.write(f"**Requested by:** {p['requester']} | **Department:** {p['department']} | **Priority:** {req['priority']}")
    st.write("**Business justification:**",req["justification"])
    if req.get("application"):st.write("**Application:**",req["application"])
    if payload["asset"]:
        st.write("**Verified asset:**",payload["asset"]["id"],payload["asset"]["compliance"])
    with st.expander("Policy evidence for review",expanded=True):
        for d in payload["evidence"]:
            st.markdown(f"**{d['id']} · {d['title']} · v{d['version']}**")
            st.caption(d["section"]);st.write(d["text"])
    st.caption("Review ID: "+p["id"])
    if p.get("decision_reason"): st.write("Decision:",p["decision_reason"])

def render_department_bars(frame, metrics, title):
    """Render simple HTML/CSS bars without Altair or native chart dependencies."""
    st.markdown(f"#### {title}")
    values = []
    for _, row in frame.iterrows():
        for metric in metrics:
            values.append(float(row[metric]))
    max_value = max(values, default=0) or 1
    colors = ["#4057A8", "#D99A32", "#279B83", "#C65B65"]
    html = ['<div style="width:100%;padding:8px 0 4px 0;">']
    for _, row in frame.iterrows():
        dept = str(row["Department"])
        html.append(f'<div style="margin:12px 0 16px 0;"><div style="font-weight:700;margin-bottom:7px;color:#24324A;">{dept}</div>')
        for idx, metric in enumerate(metrics):
            value = float(row[metric])
            width = max(0, min(100, (value / max_value) * 100))
            color = colors[idx % len(colors)]
            html.append(
                '<div style="display:flex;align-items:center;gap:10px;margin:5px 0;">'
                f'<div style="width:145px;min-width:145px;font-size:12px;color:#46536A;">{metric}</div>'
                '<div style="flex:1;background:#EDF0F6;height:13px;border-radius:8px;overflow:hidden;">'
                f'<div style="width:{width:.1f}%;height:13px;background:{color};border-radius:8px;"></div></div>'
                f'<div style="width:34px;text-align:right;font-size:12px;font-weight:700;color:#24324A;">{int(value)}</div>'
                '</div>'
            )
        html.append('</div>')
    html.append('</div>')
    st.markdown("".join(html), unsafe_allow_html=True)


with st.sidebar:
    st.markdown("## SERVICEOPS AI")
    st.caption("AI-FDE Day 8 integration • V1.0")
    st.divider()
    account=st.selectbox("Training identity",list(ACCOUNTS),key="account_selection")
    username=ACCOUNTS[account]
    if st.session_state.get("username")!=username:
        for key in list(st.session_state.keys()):
            if key not in ("username","account_selection"): del st.session_state[key]
        st.session_state.username=username
    token=os.getenv("FDE_TOKEN_"+username.upper(),"demo-"+username)
    client=ServiceClient(token)
    st.caption("Local demonstration credentials. No real employee data.")
    try: me=client.get("/v1/me")
    except ApiError as e:
        st.error("API connection unavailable");me=None
    if me:
        st.write(f"**{me['name']}**")
        st.caption(f"{me['department']} · {me['role'].upper()}")
    pages=["Overview","Knowledge copilot","Request workspace","Request tracking"]
    if me and me["role"]=="approver": pages=["Overview","Knowledge copilot","Approval queue","Request tracking"]
    page=st.radio("Workspace",pages,label_visibility="collapsed")
    st.divider()
    st.caption("Local classroom prototype • Fictional data only")

if not me:
    hero("Recover service connection","Start the API in a separate terminal, then retry.")
    st.code("python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000",language="bash")
    if st.button("Reconnect",type="primary"): st.rerun()
    st.stop()

if page=="Overview":
    hero("Service overview","Find policy answers, submit a service request and follow its status.")
    proposals=get("/v1/proposals")
    cases=get("/v1/cases")
    department_stats=get("/v1/analytics/departments")
    if department_stats is not None:
        st.subheader("Four-department comparative analysis")
        st.caption("Compare IT, Finance, HR and Operations. Select a department below to inspect its metrics. Bars are scaled within each metric column.")
        comparison=pd.DataFrame(department_stats).rename(columns={
            "department":"Department","total_requests":"Total requests",
            "pending":"Pending approval","approved":"Approved requests",
            "rejected":"Rejected requests","service_cases":"Service cases"
        })
        comparison["Department"]=comparison["Department"].replace({
            "IT":"IT","FINANCE":"Finance","HR":"HR","OPERATIONS":"Operations"
        })
        metric_names=["Total requests","Pending approval","Approved requests","Rejected requests","Service cases"]
        metric_cols=st.columns(4)
        metric_cols[0].metric("Departments",len(comparison))
        metric_cols[1].metric("Total requests",int(comparison["Total requests"].sum()))
        metric_cols[2].metric("Pending approval",int(comparison["Pending approval"].sum()))
        metric_cols[3].metric("Rejected requests",int(comparison["Rejected requests"].sum()))

        # Graphical comparison table: each metric cell includes a proportional bar and its value.
        palette={"Total requests":"#4057A8","Pending approval":"#D99A32",
                 "Approved requests":"#279B83","Rejected requests":"#C65B65",
                 "Service cases":"#7B61A8"}
        maxima={m:max(1,int(comparison[m].max())) for m in metric_names}
        table=['<div style="overflow-x:auto"><table style="width:100%;border-collapse:separate;border-spacing:0 7px;font-size:13px">']
        table.append('<thead><tr><th style="text-align:left;padding:10px;background:#F1F4FA">Department</th>')
        for m in metric_names:
            table.append(f'<th style="text-align:left;padding:10px;background:#F1F4FA;min-width:135px">{m}</th>')
        table.append('</tr></thead><tbody>')
        for _, row in comparison.iterrows():
            table.append(f'<tr><td style="padding:12px 10px;background:#FAFBFE;font-weight:700;white-space:nowrap">{row["Department"]}</td>')
            for m in metric_names:
                val=int(row[m]); pct=(val/maxima[m])*100
                color=palette[m]
                table.append('<td style="padding:10px;background:#FAFBFE">'
                    f'<div style="font-weight:700;margin-bottom:5px">{val}</div>'
                    '<div style="height:9px;background:#E8ECF4;border-radius:8px;overflow:hidden">'
                    f'<div style="height:9px;width:{pct:.1f}%;background:{color};border-radius:8px"></div>'
                    '</div></td>')
            table.append('</tr>')
        table.append('</tbody></table></div>')
        st.markdown(''.join(table),unsafe_allow_html=True)

        st.markdown("#### View an individual department")
        st.caption("Choose a button to display that department's metrics separately.")
        names=["IT","Finance","HR","Operations"]
        button_cols=st.columns(4)
        st.session_state.setdefault("selected_comparison_department","IT")
        for idx,name in enumerate(names):
            if button_cols[idx].button(name,key=f"view_department_{name.lower()}",
                    type="primary" if st.session_state.selected_comparison_department==name else "secondary",
                    use_container_width=True):
                st.session_state.selected_comparison_department=name
        selected=comparison[comparison["Department"]==st.session_state.selected_comparison_department]
        if not selected.empty:
            selected_row=selected.iloc[0]
            st.markdown(f"### {st.session_state.selected_comparison_department} department details")
            detail_cols=st.columns(5)
            for idx,m in enumerate(metric_names):
                detail_cols[idx].metric(m,int(selected_row[m]))
            render_department_bars(selected,["Total requests","Pending approval","Approved requests","Rejected requests","Service cases"],
                                   f"{st.session_state.selected_comparison_department} performance breakdown")
        st.divider()
    if proposals is not None and cases is not None:
        # Department/requester overview metrics, including rejected requests.
        cols=st.columns(4)
        cols[0].metric("Total requests",len(proposals))
        cols[1].metric("Awaiting approval",sum(p["status"]=="PENDING" for p in proposals))
        cols[2].metric("Rejected requests",sum(p["status"]=="REJECTED" for p in proposals))
        cols[3].metric("Service cases",len(cases))
        st.subheader("Recent requests")
        if proposals:
            st.dataframe(pd.DataFrame([{"ID":p["id"],"Service":p["payload"]["request"]["intent"],
                "Status":p["status"],"Requested by":p["requester"]} for p in proposals]),
                hide_index=True,use_container_width=True)
        else: st.info("No requests yet. Start a request in the workspace.")
    if me["role"]=="requester":
        st.info("Start in Knowledge copilot, then prepare a service request. Check Request tracking after the approver decides.")
    else:
        st.info("Open Approval queue to review the pending requests for your department.")

elif page=="Knowledge copilot":
    hero("Knowledge copilot","Retrieve authorized evidence and understand the answer before taking action.")
    l,r=st.columns([1.7,1])
    with l:
        with st.form("ask",clear_on_submit=False):
            question=st.text_area("Ask a customer policy or service question",placeholder="What are the requirements for production VPN access?",max_chars=1000)
            ask=st.form_submit_button("Search authorized knowledge",type="primary")
        if ask:
            if len(question.strip())<6:st.warning("Enter a meaningful question (at least 6 characters).")
            else:
                st.session_state.pop("answer",None)
                try:
                    with st.spinner("Retrieving authorized policy evidence..."):
                        st.session_state.answer=client.post("/v1/knowledge/query",{"question":question})
                except ApiError as e:show_error(e)
        ans=st.session_state.get("answer")
        if ans:
            st.markdown("#### Answer")
            if ans["mode"]=="ABSTAINED":st.warning(ans["answer"])
            else:st.write(ans["answer"])
            st.caption(f"Answer mode: {ans['mode']}")
            if ans.get("warning"):st.warning(ans["warning"])
    with r:
        st.subheader("Source references")
        ans=st.session_state.get("answer")
        if ans:
            for d in ans["evidence"]:
                with st.expander(f"{d['id']} · {d['title']}",expanded=True):
                    st.caption(f"{d['section']} | Version {d['version']}")
                    st.write(d["text"])
                    if d["id"] in ans["citations"]:st.caption("Cited in answer")
            if not ans["evidence"]:st.caption("No matching evidence in your permitted documents.")
        else:st.info("Source references appear here after a query.")

elif page=="Request workspace":
    hero("Request workspace","Prepare a service action with validated context and an independent approval gate.")
    st.session_state.setdefault("draft_id","REQ-"+uuid.uuid4().hex[:12].upper())
    # Persist the same ID on retries. Reset deliberately rather than on Streamlit rerun.
    if st.button("Start a new request"):
        st.session_state.draft_id="REQ-"+uuid.uuid4().hex[:12].upper()
        for key in ("proposal","retry_body","triage","triage_version","service_intent_select","triage_applied_id"):
            st.session_state.pop(key,None)
        st.rerun()
    st.caption("Request ID: "+st.session_state.draft_id)
    asset_list=get("/v1/assets")
    if asset_list is None: st.stop()
    with st.expander("Agent-assisted intake",expanded=True):
        task=st.text_area("Describe the employee's operational need",placeholder="I need production VPN access for LT-1001 to support a client",max_chars=1000)
        if st.button("Analyze request"):
            st.session_state.pop("triage",None)
            st.session_state.pop("triage_applied_id",None)
            try:
                with st.spinner("Classifying task and checking inventory..."):
                    st.session_state.triage=client.post("/v1/agent/triage",{"task":task})
                    st.session_state.triage_version=uuid.uuid4().hex
            except ApiError as e:show_error(e)
        if st.session_state.get("triage"):
            t=st.session_state.triage
            st.write("Suggested intent:",t["intent"] or "Needs clarification"," | Asset:",t["asset_id"] or "Not identified")
            st.caption("Routing mode: "+t["mode"])
            if t["warning"]:st.warning(t["warning"])
            st.info(t["next_step"])
    operations_intents={"FACILITY_MAINTENANCE","INFRASTRUCTURE_SUPPORT","EQUIPMENT_REQUEST","OPERATIONS_INCIDENT"}
    if me["department"]=="OPERATIONS":
        available_intents={label:code for label,code in INTENTS.items() if code in operations_intents}
    else:
        available_intents={label:code for label,code in INTENTS.items() if code not in operations_intents}

    # Apply a fresh AI suggestion to the selectbox exactly once. This avoids
    # resetting a choice the user has manually changed on later reruns.
    triage=st.session_state.get("triage")
    if triage and st.session_state.get("triage_applied_id") != st.session_state.get("triage_version"):

        suggested_label=next((label for label,code in available_intents.items() if code==triage.get("intent")),None)
        if suggested_label:
            st.session_state["service_intent_select"]=suggested_label
        st.session_state["triage_applied_id"]=st.session_state.get("triage_version")

    current_options=list(available_intents)
    if st.session_state.get("service_intent_select") not in current_options:
        st.session_state["service_intent_select"]=current_options[0]
    intent_label=st.selectbox("Service intent",current_options,key="service_intent_select")
    intent=available_intents[intent_label]
    asset_options=["Not applicable"]+[f"{a['id']} · {a['model']} · {a['compliance']}" for a in asset_list]
    asset_sel=st.selectbox("Authorized device",asset_options)
    if intent in ("VPN_ACCESS","DEVICE_REMEDIATION","HARDWARE_REPLACEMENT"):st.caption("An asset must be selected for this workflow.")
    if intent in ("FACILITY_MAINTENANCE","INFRASTRUCTURE_SUPPORT","EQUIPMENT_REQUEST","OPERATIONS_INCIDENT"):
        st.caption("Operations requests are routed to the independent Operations approval queue.")
    with st.form("proposal_form",clear_on_submit=False):
        app=st.text_input("Application name",disabled=intent!="SOFTWARE_ACCESS",max_chars=80)
        priority=st.selectbox("Priority",["P3","P2","P1"] if intent=="INCIDENT" else ["P3"])
        why=st.text_area("Business justification and impact",max_chars=1000,placeholder="Describe why this request is needed, affected service and business impact.")
        submit=st.form_submit_button("Validate & submit for review",type="primary")
    if submit:
        if len(why.strip())<20:st.warning("Add at least 20 characters of business justification.")
        else:
            body={"request_id":st.session_state.draft_id,"intent":intent,"asset_id":None if asset_sel=="Not applicable" else asset_sel.split(" · ")[0],
                  "application":app or None if intent=="SOFTWARE_ACCESS" else None,"justification":why,"priority":priority}
            # Keep the exact submitted body if a transport failure makes the outcome uncertain.
            st.session_state.pop("retry_body",None)
            try:
                with st.spinner("Checking policy and asset context..."):
                    st.session_state.proposal=client.post("/v1/proposals",body)
                st.success("Validated proposal recorded. No service case has been created by this step.")
            except ApiError as e:
                if e.status==0: st.session_state.retry_body=body
                show_error(e)
    if st.session_state.get("retry_body"):
        st.info("The last submission did not receive a response. Retry the exact same request, or check Request tracking first.")
        if st.button("Retry last submission"):
            try:
                st.session_state.proposal=client.post("/v1/proposals",st.session_state.retry_body)
                st.session_state.pop("retry_body",None)
                st.success("Proposal confirmed. Check its status below.")
            except ApiError as e:
                if e.status!=0: st.session_state.pop("retry_body",None)
                show_error(e)
    if st.session_state.get("proposal"):
        st.subheader("Submitted review package");proposal_card(st.session_state.proposal)
    history=get("/v1/proposals")
    if history:
        st.subheader("Your requests")
        st.dataframe(pd.DataFrame([{"ID":p["id"],"Intent":p["payload"]["request"]["intent"],"Status":p["status"],"Created":p["created"],"Approver":p["approver"]} for p in history]),hide_index=True,use_container_width=True)

elif page=="Approval queue":
    hero("Independent approval queue","Review the proposed action, supporting policy and business reason before recording a decision.")
    ps=get("/v1/proposals")
    if ps is not None:
        pending=[p for p in ps if p["status"]=="PENDING"]
        rejected=[p for p in ps if p["status"]=="REJECTED"]
        approved=[p for p in ps if p["status"]=="SUBMITTED"]
        metric_cols=st.columns(3)
        metric_cols[0].metric("Pending decisions",len(pending))
        metric_cols[1].metric("Rejected requests",len(rejected))
        metric_cols[2].metric("Approved requests",len(approved))
        if pending:
            selected=st.selectbox("Select proposal",[p["id"] for p in pending])
            p=next(x for x in pending if x["id"]==selected)
            proposal_card(p)
            with st.form("decision_"+selected):
                decision=st.radio("Decision",["APPROVE","REJECT"],horizontal=True)
                reason=st.text_area("Decision rationale",max_chars=500)
                submitted=st.form_submit_button("Commit decision",type="primary")
            if submitted:
                if len(reason.strip())<10:st.warning("Record a decision rationale of at least 10 characters.")
                else:
                    try:
                        result=client.post(f"/v1/proposals/{selected}/decision",{"version":p["version"],"decision":decision,"reason":reason})
                        st.session_state.decision_message=("Case created: "+result["case"]["id"]) if result["case"] else "Proposal rejected. No case created."
                        st.rerun()
                    except ApiError as e:show_error(e)
        else:st.info("No pending proposals for this department.")
        if st.session_state.get("decision_message"):st.success(st.session_state.pop("decision_message"))
        if ps:
            st.subheader("Decision history")
            st.dataframe(pd.DataFrame([{"ID":p["id"],"Status":p["status"],"Requester":p["requester"],"Approver":p["approver"],"Decision":p["decision_reason"]} for p in ps]),hide_index=True,use_container_width=True)

elif page=="Request tracking":
    hero("Request tracking","Review your request status and the service case receipt after approval.")
    proposals=get("/v1/proposals")
    cases=get("/v1/cases")
    if proposals is not None and cases is not None:
        summary_cols=st.columns(4)
        summary_cols[0].metric("Total requests",len(proposals))
        summary_cols[1].metric("Awaiting approval",sum(p["status"]=="PENDING" for p in proposals))
        summary_cols[2].metric("Rejected requests",sum(p["status"]=="REJECTED" for p in proposals))
        summary_cols[3].metric("Service cases",len(cases))
        st.subheader("Request status")
        if proposals:
            status=st.multiselect("Filter request status",["PENDING","SUBMITTED","REJECTED"],
                                  default=["PENDING","SUBMITTED","REJECTED"])
            case_by_request={c["proposal_id"]:c for c in cases}
            rows=[{"Request ID":p["id"],"Service":p["payload"]["request"]["intent"],
                    "Status":p["status"],"Case ID":case_by_request.get(p["id"],{}).get("id","—"),
                    "Decision":p["decision_reason"] or "Awaiting approver"} for p in proposals if p["status"] in status]
            if rows: st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
            else: st.info("No requests match the selected statuses.")
        else: st.info("No requests yet.")
        st.subheader("Service case receipts")
        if cases:
            st.dataframe(pd.DataFrame(cases)[["id","proposal_id","intent","priority","status","created"]],
                hide_index=True,use_container_width=True)
        else: st.info("A service case appears here only after approval.")
        st.caption("A case receipt confirms a local service request. It does not grant VPN access or purchase equipment.")
