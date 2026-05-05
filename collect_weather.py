import requests
import boto3
import json
from datetime import datetime

# ─── Configuration ───────────────────────────────────────
API_KEY = "8453db2d838491e7db2b568ed285810e"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

CITIES = [
    {"name": "Marrakech", "lat": 31.6295, "lon": -7.9811},
    {"name": "Tanger",    "lat": 35.7595, "lon": -5.8340},
    {"name": "Dakhla",    "lat": 23.6848, "lon": -15.9570},
    {"name": "Essaouira", "lat": 31.5085, "lon": -9.7595},
]

# ─── MinIO Configuration ─────────────────────────────────
s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
)

BUCKET = "bronze"
today = datetime.now().strftime("%Y-%m-%d")
hour  = datetime.now().strftime("%Hh")

# ─── Collecte et stockage ────────────────────────────────
for city in CITIES:
    print(f"📡 Collecte des données pour {city['name']}...")

    response = requests.get(BASE_URL, params={
        "lat":   city["lat"],
        "lon":   city["lon"],
        "appid": API_KEY,
        "units": "metric"
    })

    data = response.json()

    # Chemin dans MinIO : weather_raw/city=Marrakech/date=2026-04-23/data_14h.json
    key = f"weather_raw/city={city['name']}/date={today}/data_{hour}.json"

    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(data, indent=2),
        ContentType="application/json"
    )

    print(f"  ✅ Stocké dans MinIO : {key}")

print("\n🎉 Ingestion terminée !")