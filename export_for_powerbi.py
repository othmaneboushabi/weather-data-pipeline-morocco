import boto3
import json
import csv
import os

# ─── Connexion MinIO ──────────────────────────────────────
s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
)

# ─── Crée le dossier export ──────────────────────────────
os.makedirs("powerbi_data", exist_ok=True)

# ─── Lire tous les fichiers Gold ─────────────────────────
print("📂 Lecture des données Gold...")
objects = s3.list_objects_v2(Bucket="gold", Prefix="weather_analytics/")

cities = []
for obj in objects.get("Contents", []):
    key = obj["Key"]
    if "summary.json" in key:
        continue

    response = s3.get_object(Bucket="gold", Key=key)
    data = json.loads(response["Body"].read())
    cities.append(data)
    print(f"  ✅ Lu : {data['city']} — Score : {data['weather_score']}")

# ─── Exporte en CSV ───────────────────────────────────────
csv_path = "powerbi_data\\weather_data.csv"
fields = [
    "city", "country", "latitude", "longitude",
    "temperature_c", "feels_like_c", "temp_min_c", "temp_max_c",
    "humidity_pct", "pressure_hpa", "weather_main", "weather_description",
    "wind_speed_ms", "clouds_pct", "visibility_m",
    "weather_score", "rank", "is_best_city",
    "score_date", "event_timestamp", "ingestion_timestamp"
]

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(cities)

print(f"\n✅ CSV exporté : {csv_path}")
print(f"   {len(cities)} villes exportées")
print("\n🎉 Export terminé ! Ouvre Power BI et charge ce fichier.")