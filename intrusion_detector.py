import joblib
import pandas as pd


class IntrusionDetector:

    def __init__(self, model_path="ids_model.joblib",
                 threshold=0.5):

        saved = joblib.load(model_path)

        self.model = saved["model"]
        self.features = saved["features"]
        self.threshold = threshold

    def predict(self, device_ip, features):

        input_data = pd.DataFrame([{
            key: features[key]
            for key in self.features
        }])

        probability = float(
            self.model.predict_proba(input_data)[0][1]
        )

        is_intrusion = probability >= self.threshold

        return {
            "device_ip": device_ip,
            "prediction": int(is_intrusion),
            "status": "INTRUSION" if is_intrusion else "NORMAL",
            "probability": round(probability, 4),
            "features": features
        }