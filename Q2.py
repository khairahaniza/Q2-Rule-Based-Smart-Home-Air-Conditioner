# app.py
import json
import operator
from typing import Dict, Any, List, Tuple
import streamlit as st

# ----------------------------
# 1. Load rules from JSON file
# ----------------------------
with open("json_q2.txt", "r") as f:
    RULES = json.load(f)

# ----------------------------
# 2. Rule engine
# ----------------------------
OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}

def evaluate_condition(facts: Dict[str, Any], cond: List[Any]) -> bool:
    field, op, value = cond
    if field not in facts or op not in OPS:
        return False
    return OPS[op](facts[field], value)

def rule_matches(facts: Dict[str, Any], rule: Dict[str, Any]) -> bool:
    return all(evaluate_condition(facts, c) for c in rule["conditions"])

def run_rules(
    facts: Dict[str, Any],
    rules: List[Dict[str, Any]]
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:

    fired = [r for r in rules if rule_matches(facts, r)]

    if not fired:
        return {
            "ac_mode": "ECO",
            "fan_speed": "LOW",
            "setpoint": 27,
            "reason": "Default energy saving"
        }, []

    fired.sort(key=lambda r: r["priority"], reverse=True)
    return fired[0]["action"], fired

# ----------------------------
# 3. Streamlit UI
# ----------------------------
st.set_page_config(
    page_title="Rule-Based Smart Home AC Controller",
    layout="wide"
)

st.title("Rule-Based Smart Home Air Conditioner")

with st.sidebar:
    st.header("Home Conditions")

    temperature = st.number_input("Temperature (°C)", value=22)
    humidity = st.number_input("Humidity (%)", value=46)
    occupancy = st.selectbox("Occupancy", ["OCCUPIED", "EMPTY"])
    time_of_day = st.selectbox("Time of day", ["MORNING", "EVENING", "NIGHT"])
    windows_open = st.checkbox("Windows open", value=False)

    run = st.button("Evaluate", type="primary")

facts = {
    "temperature": temperature,
    "humidity": humidity,
    "occupancy": occupancy,
    "time_of_day": time_of_day,
    "windows_open": windows_open
}

st.subheader("Current Facts")
st.json(facts)

if run:
    action, fired_rules = run_rules(facts, RULES)

    st.subheader("Final AC Decision")
    st.success(
        f"""
        **AC Mode:** {action['ac_mode']}  
        **Fan Speed:** {action['fan_speed']}  
        **Setpoint:** {action['setpoint']}  
        **Reason:** {action['reason']}
        """
    )

    st.subheader("Triggered Rules (Priority Order)")
    for r in fired_rules:
        st.write(f"• {r['name']} (priority {r['priority']})")
