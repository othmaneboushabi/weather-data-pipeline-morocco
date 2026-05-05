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

SILVER_BUCKET = "silver"
GOLD_BUCKET   = "gold"

# ─── Crée le bucket gold s'il n'existe pas ───────────────
existing = [b["Name"] for b in s3.list_buckets()["Buckets"]]
if "gold" not in existing:
    s3.create_bucket(Bucket="gold")
    print("✅ Bucket 'gold' créé")

# ─── Fonction de calcul du score météo ───────────────────
def calculate_score(data):
    score = 100

    # Température idéale : 20-28°C
    temp = data["temperature_c"]
    if 20 <= temp <= 28:
        score += 20
    elif 15 <= temp < 20 or 28 < temp <= 35:
        score -= 10
    else:
        score -= 30

    # Humidité : idéale < 60%
    humidity = data["humidity_pct"]
    if humidity < 40:
        score += 15
    elif humidity < 60:
        score += 5
    else:
        score -= 15

    # Vent : idéal < 5 m/s
    wind = data["wind_speed_ms"]
    if wind < 3:
        score += 15
    elif wind < 6:
        score += 5
    else:
        score -= 10

    # Nuages : idéal < 30%
    clouds = data["clouds_pct"]
    if clouds < 20:
        score += 15
    elif clouds < 50:
        score += 5
    else:
        score -= 10

    # Météo principale
    weather = data["weather_main"]
    if weather == "Clear":
        score += 20
    elif weather == "Clouds":
        score += 5
    elif weather in ["Rain", "Drizzle", "Thunderstorm"]:
        score -= 30
    elif weather == "Snow":
        score -= 20

    return max(0, min(score, 200))

# ─── Lire tous les fichiers Silver ───────────────────────
print("📂 Lecture des fichiers Silver...")
objects = s3.list_objects_v2(Bucket=SILVER_BUCKET, Prefix="weather_clean/")

if "Contents" not in objects:
    print("❌ Aucun fichier trouvé dans Silver !")
    exit()

cities_data = []

for obj in objects["Contents"]:
    key = obj["Key"]
    response = s3.get_object(Bucket=SILVER_BUCKET, Key=key)
    data = json.loads(response["Body"].read())

    score = calculate_score(data)

    gold_data = {
        **data,
        "weather_score":    score,
        "score_date":       datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
    }

    cities_data.append(gold_data)
    print(f"  📊 {data['city']:12} → Score : {score}")

# ─── Classement des villes ────────────────────────────────
cities_data.sort(key=lambda x: x["weather_score"], reverse=True)

for rank, city in enumerate(cities_data, 1):
    city["rank"]         = rank
    city["is_best_city"] = (rank == 1)

best_city = cities_data[0]["city"]
print(f"\n🏆 Meilleure ville : {best_city} !")

# ─── Stocker chaque ville dans Gold ──────────────────────
today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
hour  = datetime.now(timezone.utc).strftime("%Hh")

for city in cities_data:
    gold_key = f"weather_analytics/date={today}/rank{city['rank']}_{city['city']}.json"

    s3.put_object(
        Bucket=GOLD_BUCKET,
        Key=gold_key,
        Body=json.dumps(city, indent=2, ensure_ascii=False),
        ContentType="application/json"
    )
    print(f"  ✅ Stocké : {gold_key}")

# ─── Stocker aussi un fichier résumé ─────────────────────
summary = {
    "date":      today,
    "best_city": best_city,
    "ranking": [
        {
            "rank":          c["rank"],
            "city":          c["city"],
            "score":         c["weather_score"],
            "temperature_c": c["temperature_c"],
            "weather":       c["weather_main"],
        }
        for c in cities_data
    ]
}

s3.put_object(
    Bucket=GOLD_BUCKET,
    Key=f"weather_analytics/date={today}/summary.json",
    Body=json.dumps(summary, indent=2, ensure_ascii=False),
    ContentType="application/json"
)

print(f"\n📋 Résumé stocké : weather_analytics/date={today}/summary.json")
print("\n🎉 Transformation Gold terminée !")