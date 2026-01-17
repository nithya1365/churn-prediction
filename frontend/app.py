import streamlit as st
import requests

# ------------------ CONFIG ------------------
API_URL = "http://13.203.208.143/predict"

st.set_page_config(
    page_title="Customer Churn Predictor",
    page_icon="📊",
    layout="centered"
)

st.title("📊 Customer Churn Prediction")
st.write("Fill customer details and predict churn risk using the deployed ML API.")

# ------------------ INPUTS ------------------

st.subheader("Basic Information")
SeniorCitizen_cb = st.checkbox("Senior Citizen (60+)")
SeniorCitizen = 1 if SeniorCitizen_cb else 0
tenure = st.number_input("Tenure (months)", min_value=0, max_value=100, value=6)
MonthlyCharges = st.number_input("Monthly Charges", min_value=0.0, value=70.4)
TotalCharges = st.number_input("Total Charges", min_value=0.0, value=422.4)

st.subheader("Services & Billing")

Partner = "Yes" if st.checkbox("Partner") else "No"
Dependents = "Yes" if st.checkbox("Dependents") else "No"
PhoneService = "Yes" if st.checkbox("Phone Service") else "No"
OnlineSecurity = "Yes" if st.checkbox("Online Security") else "No"
OnlineBackup = "Yes" if st.checkbox("Online Backup") else "No"
DeviceProtection = "Yes" if st.checkbox("Device Protection") else "No"
TechSupport = "Yes" if st.checkbox("Tech Support") else "No"
StreamingTV = "Yes" if st.checkbox("Streaming TV") else "No"
StreamingMovies = "Yes" if st.checkbox("Streaming Movies") else "No"
PaperlessBilling = "Yes" if st.checkbox("Paperless Billing") else "No"

MultipleLines = st.selectbox(
    "Multiple Lines",
    ["No", "Yes", "No phone service"]
)

InternetService = st.selectbox(
    "Internet Service",
    ["DSL", "Fiber optic", "No"]
)

Contract = st.selectbox(
    "Contract Type",
    ["Month-to-month", "One year", "Two year"]
)

PaymentMethod = st.selectbox(
    "Payment Method",
    [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)"
    ]
)

# ------------------ PREDICT ------------------

if st.button("🔍 Predict Churn"):
    payload = {
        "SeniorCitizen": SeniorCitizen,
        "tenure": tenure,
        "MonthlyCharges": MonthlyCharges,
        "TotalCharges": TotalCharges,
        "Partner": Partner,
        "Dependents": Dependents,
        "PhoneService": PhoneService,
        "MultipleLines": MultipleLines,
        "InternetService": InternetService,
        "OnlineSecurity": OnlineSecurity,
        "OnlineBackup": OnlineBackup,
        "DeviceProtection": DeviceProtection,
        "TechSupport": TechSupport,
        "StreamingTV": StreamingTV,
        "StreamingMovies": StreamingMovies,
        "Contract": Contract,
        "PaperlessBilling": PaperlessBilling,
        "PaymentMethod": PaymentMethod
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=10)

        if response.status_code == 200:
            result = response.json()
            prob = result["churn_probability"] * 100
            risk = result["risk"]

            if risk == "High":
                st.error(f"⚠️ High Churn Risk: {prob:.2f}%")
                st.write("📢 **Recommended Action:** Retention offer / discount")
            else:
                st.success(f"✅ Low Churn Risk: {prob:.2f}%")
                st.write("👍 Customer likely to stay")

        else:
            st.error(f"API Error: {response.status_code}")
            st.write(response.text)

    except Exception as e:
        st.error("❌ Unable to reach prediction service")
        st.write(str(e))