from fastapi import FastAPI, HTTPException
import pickle
import pandas as pd
import boto3
from datetime import datetime
from decimal import Decimal
import uuid
import traceback

app = FastAPI()

# ---------- DynamoDB ----------
dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")
table = dynamodb.Table("churnPredictions")

# ---------- Load ML artifacts ----------
model = pickle.load(open("app/model.pkl", "rb"))
features = pickle.load(open("app/features.pkl", "rb"))
scaler = pickle.load(open("app/scaler.pkl", "rb"))

# ---------- Helper ----------
def convert_floats_to_decimal(obj):
    """Recursively convert all floats to Decimal for DynamoDB"""
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, int):
        return obj
    if isinstance(obj, dict):
        return {k: convert_floats_to_decimal(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_floats_to_decimal(i) for i in obj]
    if isinstance(obj, str):
        return obj
    if obj is None:
        return obj
    return str(obj)

@app.get("/")
def health():
    return {"status": "Churn API running"}

@app.post("/predict")
def predict(data: dict):
    print("=" * 60)
    print("STEP 1: Received data")
    print(data)
    
    try:
        # Customer ID
        customer_id = data.get("customerId", str(uuid.uuid4()))
        print(f"STEP 2: Customer ID = {customer_id}")

        # ---------- ML Prediction ----------
        print("STEP 3: Starting ML prediction")
        df = pd.DataFrame([data])
        df_encoded = pd.get_dummies(df)
        df_encoded = df_encoded.reindex(columns=features, fill_value=0)
        X_scaled = scaler.transform(df_encoded)

        prob = float(model.predict_proba(X_scaled)[0][1])
        risk = "High" if prob > 0.5 else "Low"
        print(f"STEP 4: Prediction complete - prob={prob}, risk={risk}")

        # ---------- DynamoDB Item ----------
        print("STEP 5: Building DynamoDB item")
        item = {
            "customerId": customer_id,                     
            "timestamp": datetime.utcnow().isoformat(),    
            "churn_probability": Decimal(str(prob)),       
            "risk": risk,
            "input_data": convert_floats_to_decimal(data)  
        }
        
        print("STEP 6: Item to be written:")
        print(f"  Keys: {list(item.keys())}")
        print(f"  customerId type: {type(item['customerId'])}")
        print(f"  timestamp type: {type(item['timestamp'])}")
        print(f"  Item: {item}")

        # Write to DynamoDB
        print("STEP 7: Writing to DynamoDB...")
        table.put_item(Item=item)
        print("STEP 8: Successfully written to DynamoDB!")

        return {
            "customerId": customer_id,
            "churn_probability": prob,
            "risk": risk
        }
    
    except Exception as e:
        print("=" * 60)
        print(f"❌ ERROR OCCURRED: {str(e)}")
        print("Full traceback:")
        traceback.print_exc()
        print("=" * 60)
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")