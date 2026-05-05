import boto3
import json
from datetime import datetime, timezone

# ─── Connexion MinIO ──────────────────────────────────────
s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
)

BRONZE_BUCKET = "bronze"
SILVER_BUCKET = "silver"

# ─── Crée le bucket silver s'il n'existe pas ─────────────
existing = [b["Name"] for b in s3.list_buckets()["Buckets"]]
if "silver" not in existing:
    s3.create_bucket(Bucket="silver")
    print("✅ Bucket 'silver' créé")

# ─── Liste tous les fichiers Bronze ──────────────────────
print("📂 Lecture des fichiers Bronze...")
objects = s3.list_objects_v2(Bucket=BRONZE_BUCKET, Prefix="weather_raw/")

if "Contents" not in objects:
    print("❌ Aucun fichier trouvé dans Bronze !")
    exit()

ingestion_time = datetime.now(timezone.utc).isoformat()

for obj in objects["Contents"]:
    key = obj["Key"]
    print(f"\n  📄 Traitement : {key}")

    # ── Lire le fichier JSON depuis Bronze ────────────────
    response = s3.get_object(Bucket=BRONZE_BUCKET, Key=key)
    raw_data = json.loads(response["Body"].read())

    # ── Extraire les champs utiles ────────────────────────
    try:
        clean_data = {
            "city":                raw_data["name"],
            "country":             raw_data["sys"]["country"],
            "latitude":            float(raw_data["coord"]["lat"]),
            "longitude":           float(raw_data["coord"]["lon"]),
            "temperature_c":       float(raw_data["main"]["temp"]),
            "feels_like_c":        float(raw_data["main"]["feels_like"]),
            "temp_min_c":          float(raw_data["main"]["temp_min"]),
            "temp_max_c":          float(raw_data["main"]["temp_max"]),
            "humidity_pct":        int(raw_data["main"]["humidity"]),
            "pressure_hpa":        int(raw_data["main"]["pressure"]),
            "weather_main":        raw_data["weather"][0]["main"],
            "weather_description": raw_data["weather"][0]["description"],
            "wind_speed_ms":       float(raw_data["wind"]["speed"]),
            "wind_deg":            int(raw_data["wind"].get("deg", 0)),
            "clouds_pct":          int(raw_data["clouds"]["all"]),
            "visibility_m":        int(raw_data.get("visibility", 0)),
            "event_timestamp":     datetime.utcfromtimestamp(
                                       raw_data["dt"]
                                   ).isoformat(),
            "ingestion_timestamp": ingestion_time,
        }
    except KeyError as e:
        print(f"  ⚠️  Champ manquant : {e} — fichier ignoré")
        continue

    # ── Construire le chemin Silver ───────────────────────
    # bronze: weather_raw/city=Marrakech/date=2026-04-23/data_17h.json
    # silver: weather_clean/city=Marrakech/date=2026-04-23/data_17h.json
    silver_key = key.replace("weather_raw/", "weather_clean/")

    # ── Stocker dans Silver ───────────────────────────────
    s3.put_object(
        Bucket=SILVER_BUCKET,
        Key=silver_key,
        Body=json.dumps(clean_data, indent=2, ensure_ascii=False),
        ContentType="application/json"
    )
    print(f"  ✅ Stocké dans Silver : {silver_key}")

print("\n🎉 Transformation Silver terminée !")