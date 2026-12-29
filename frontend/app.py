"""Local Streamlit interface for the HousePredict API."""

import os

import httpx
import streamlit as st

API = os.environ.get("HOUSEPREDICT_API_URL", "http://127.0.0.1:8000").rstrip("/")
DEFAULTS = {
    "GrLivArea": 1600.0, "OverallQual": 7, "YearBuilt": 2005, "BedroomAbvGr": 3,
    "FullBath": 2, "GarageCars": 2, "Neighborhood": "NAmes", "LotArea": 8500.0,
    "TotalBsmtSF": 900.0,
}

st.set_page_config(page_title="HousePredict")
st.title("HousePredict")
st.write("Explore how property characteristics affect an estimated sale price.")
st.caption("Educational demo for Ames, Iowa sales from 2006–2010. Estimates are in historical USD and are unsuitable for professional valuation.")

try:
    response = httpx.get(f"{API}/api/v1/model/info", timeout=5)
    response.raise_for_status()
    model = response.json()
except (httpx.HTTPError, ValueError):
    st.error("The prediction service is unavailable. Try again shortly.")
    st.button("Retry")
    st.stop()

with st.form("property"):
    values = {}
    for name, field in model["inputs"].items():
        label = field["title"]
        if "enum" in field:
            choices = field["enum"]
            values[name] = st.selectbox(label, choices, index=choices.index(DEFAULTS[name]))
        else:
            input_type = int if field["type"] == "integer" else float
            values[name] = st.number_input(
                label, min_value=input_type(field["minimum"]), max_value=input_type(field["maximum"]),
                value=input_type(DEFAULTS[name]), step=input_type(1),
            )
    submitted = st.form_submit_button("Estimate sale price", type="primary")

if submitted:
    try:
        with st.spinner("Estimating sale price…"):
            response = httpx.post(f"{API}/api/v1/predict", json=values, timeout=5)
            response.raise_for_status()
            prediction = response.json()
        price = prediction["prediction_usd"]
        previous = st.session_state.get("last_price")
        st.metric("Estimated sale price", f"${price:,.0f} USD", delta=None if previous is None else f"{price - previous:+,.0f} USD")
        st.session_state["last_price"] = price
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 422:
            errors = error.response.json()["detail"]
            for item in errors:
                name = item["loc"][-1]
                label = model["inputs"].get(name, {}).get("title", name)
                st.error(f"{label} — {item['msg']}")
        else:
            st.error("The prediction service could not complete the request. Please try again.")
    except (httpx.RequestError, ValueError):
        st.error("The prediction service could not complete the request. Please try again.")

st.caption(f"Model {model['model_version']} · {model['algorithm']} · {model['approval_status']}")
