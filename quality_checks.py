import boto3
import json

# ─── Connexion MinIO ──────────────────────────────────────
s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
)

errors   = []
warnings = []

def check(condition, message, layer):
    if condition:
        print(f"  ✅ {message}")
    else:
        print(f"  ❌ ERREUR : {message}")
        errors.append(f"[{layer}] {message}")

def warn(condition, message, layer):
    if condition:
        print(f"  ✅ {message}")
    else:
        print(f"  ⚠️  WARNING : {message}")
        warnings.append(f"[{layer}] {message}")

# ════════════════════════════════════════════════════════
# TEST 1 — BRONZE LAYER
# ════════════════════════════════════════════════════════
print("\n📦 BRONZE LAYER — Tests")
print("─" * 40)

bronze_objects = s3.list_objects_v2(Bucket="bronze", Prefix="weather_raw/")
bronze_files   = bronze_objects.get("Contents", [])

check(len(bronze_files) >= 4,
      f"Au moins 4 fichiers présents ({len(bronze_files)} trouvés)",
      "BRONZE")

cities_found = set()
for obj in bronze_files:
    key  = obj["Key"]
    resp = s3.get_object(Bucket="bronze", Key=key)
    data = json.loads(resp["Body"].read())

    city = data.get("name", "unknown")
    cities_found.add(city)

    check("coord"   in data, f"{city} — champ 'coord' présent",    "BRONZE")
    check("main"    in data, f"{city} — champ 'main' présent",     "BRONZE")
    check("weather" in data, f"{city} — champ 'weather' présent",  "BRONZE")
    check("wind"    in data, f"{city} — champ 'wind' présent",     "BRONZE")
    check(data.get("cod") == 200,
          f"{city} — code API valide (cod=200)", "BRONZE")

check(len(cities_found) == 4,
      f"4 villes distinctes trouvées : {cities_found}", "BRONZE")

# ════════════════════════════════════════════════════════
# TEST 2 — SILVER LAYER
# ════════════════════════════════════════════════════════
print("\n🥈 SILVER LAYER — Tests")
print("─" * 40)

silver_objects = s3.list_objects_v2(Bucket="silver", Prefix="weather_clean/")
silver_files   = silver_objects.get("Contents", [])

check(len(silver_files) >= 4,
      f"Au moins 4 fichiers présents ({len(silver_files)} trouvés)",
      "SILVER")

REQUIRED_FIELDS = [
    "city", "temperature_c", "humidity_pct", "pressure_hpa",
    "weather_main", "wind_speed_ms", "clouds_pct",
    "event_timestamp", "ingestion_timestamp"
]

for obj in silver_files:
    key  = obj["Key"]
    resp = s3.get_object(Bucket="silver", Key=key)
    data = json.loads(resp["Body"].read())
    city = data.get("city", "unknown")

    # Champs requis
    for field in REQUIRED_FIELDS:
        check(field in data and data[field] is not None,
              f"{city} — champ '{field}' présent et non nul", "SILVER")

    # Types de données
    check(isinstance(data.get("temperature_c"), float),
          f"{city} — temperature_c est un float", "SILVER")
    check(isinstance(data.get("humidity_pct"), int),
          f"{city} — humidity_pct est un int", "SILVER")
    check(isinstance(data.get("wind_speed_ms"), float),
          f"{city} — wind_speed_ms est un float", "SILVER")

    # Plages de valeurs
    warn(-20 <= data.get("temperature_c", 0) <= 60,
         f"{city} — température cohérente ({data.get('temperature_c')}°C)",
         "SILVER")
    warn(0 <= data.get("humidity_pct", -1) <= 100,
         f"{city} — humidité cohérente ({data.get('humidity_pct')}%)",
         "SILVER")
    warn(data.get("wind_speed_ms", -1) >= 0,
         f"{city} — vitesse vent cohérente ({data.get('wind_speed_ms')} m/s)",
         "SILVER")

# ════════════════════════════════════════════════════════
# TEST 3 — GOLD LAYER
# ════════════════════════════════════════════════════════
print("\n🥇 GOLD LAYER — Tests")
print("─" * 40)

gold_objects = s3.list_objects_v2(Bucket="gold", Prefix="weather_analytics/")
gold_files   = gold_objects.get("Contents", [])

check(len(gold_files) >= 5,
      f"Au moins 5 fichiers présents ({len(gold_files)} trouvés)", "GOLD")

# Vérifie le fichier summary
summary_files = [f for f in gold_files if "summary.json" in f["Key"]]
check(len(summary_files) >= 1, "Fichier summary.json présent", "GOLD")

if summary_files:
    resp    = s3.get_object(Bucket="gold", Key=summary_files[0]["Key"])
    summary = json.loads(resp["Body"].read())

    check("best_city" in summary,
          f"Meilleure ville identifiée : {summary.get('best_city')}", "GOLD")
    check("ranking"   in summary,
          f"Classement présent ({len(summary.get('ranking', []))} villes)",
          "GOLD")

    ranking = summary.get("ranking", [])
    scores  = [c["score"] for c in ranking]

    check(all(0 <= s <= 200 for s in scores),
          f"Tous les scores entre 0 et 200 : {scores}", "GOLD")
    check(scores == sorted(scores, reverse=True),
          "Classement trié du meilleur au moins bon", "GOLD")
    check(len(ranking) == 4,
          f"4 villes classées", "GOLD")

# ════════════════════════════════════════════════════════
# RAPPORT FINAL
# ════════════════════════════════════════════════════════
print("\n" + "═" * 40)
print("📊 RAPPORT QUALITÉ")
print("═" * 40)

total  = len(errors) + len(warnings)
passed = (len(errors) == 0)

if passed:
    print(f"✅ Tous les tests passés !")
    print(f"⚠️  Warnings : {len(warnings)}")
else:
    print(f"❌ {len(errors)} erreur(s) détectée(s) :")
    for e in errors:
        print(f"   → {e}")

if warnings:
    print(f"\n⚠️  {len(warnings)} warning(s) :")
    for w in warnings:
        print(f"   → {w}")

print(f"\n🏆 Pipeline : {'VALIDE ✅' if passed else 'INVALIDE ❌'}")