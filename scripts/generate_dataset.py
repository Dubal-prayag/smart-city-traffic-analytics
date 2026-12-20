#!/usr/bin/env python3
"""
generate_dataset.py
--------------------
Generates a realistic SYNTHETIC (not real-world) traffic/accident dataset
for the Smart City Traffic & Accident Big Data Analytics System.

Usage:
    python scripts/generate_dataset.py --rows 100000
    python scripts/generate_dataset.py --rows 10000 --out data/accidents.csv
    python scripts/generate_dataset.py --rows 500000 --seed 42

IMPORTANT: This data is 100% synthetic / demo data generated with a fixed
statistical model. It does NOT represent real accidents, real people, or
real locations, and must never be presented as real-world data.
"""

import argparse
import csv
import os
import random
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Reference data (synthetic Indian smart-city style values; purely illustrative)
# ---------------------------------------------------------------------------

CITIES = {
    "Ahmedabad": {
        "districts": ["Navrangpura", "Maninagar", "Bopal", "Satellite", "Vastrapur"],
        "lat": 23.0225, "lon": 72.5714,
    },
    "Surat": {
        "districts": ["Adajan", "Vesu", "Katargam", "Varachha", "Pal"],
        "lat": 21.1702, "lon": 72.8311,
    },
    "Rajkot": {
        "districts": ["Kalawad Road", "University Road", "Race Course", "Gondal Road"],
        "lat": 22.3039, "lon": 70.8022,
    },
    "Vadodara": {
        "districts": ["Alkapuri", "Gotri", "Manjalpur", "Sayajigunj"],
        "lat": 22.3072, "lon": 73.1812,
    },
    "Pune": {
        "districts": ["Kothrud", "Hinjewadi", "Viman Nagar", "Hadapsar", "Shivajinagar"],
        "lat": 18.5204, "lon": 73.8567,
    },
    "Bengaluru": {
        "districts": ["Whitefield", "Koramangala", "Indiranagar", "Electronic City", "Yelahanka"],
        "lat": 12.9716, "lon": 77.5946,
    },
    "Hyderabad": {
        "districts": ["Gachibowli", "Madhapur", "Kukatpally", "Secunderabad"],
        "lat": 17.3850, "lon": 78.4867,
    },
    "Jaipur": {
        "districts": ["Malviya Nagar", "Vaishali Nagar", "C-Scheme", "Mansarovar"],
        "lat": 26.9124, "lon": 75.7873,
    },
}

WEATHER_CONDITIONS = ["Clear", "Rainy", "Foggy", "Cloudy", "Windy", "Stormy"]
WEATHER_WEIGHTS = [0.45, 0.18, 0.10, 0.15, 0.08, 0.04]

ROAD_CONDITIONS = ["Dry", "Wet", "Under Construction", "Potholed", "Icy", "Flooded"]
ROAD_WEIGHTS = [0.50, 0.20, 0.10, 0.12, 0.03, 0.05]

VEHICLE_TYPES = ["Two-Wheeler", "Car", "Bus", "Truck", "Auto-Rickshaw", "Bicycle", "Pedestrian-Involved"]
VEHICLE_WEIGHTS = [0.38, 0.28, 0.06, 0.10, 0.10, 0.04, 0.04]

ACCIDENT_TYPES = ["Collision", "Rear-End", "Hit and Run", "Skidding", "Rollover", "Pedestrian Hit", "Head-On"]
ACCIDENT_TYPE_WEIGHTS = [0.30, 0.20, 0.12, 0.12, 0.06, 0.12, 0.08]

SEVERITY_LEVELS = ["Minor", "Moderate", "Severe", "Fatal"]
SEVERITY_WEIGHTS = [0.45, 0.30, 0.18, 0.07]

TRAFFIC_DENSITY = ["Low", "Medium", "High", "Very High"]
TRAFFIC_WEIGHTS = [0.25, 0.35, 0.28, 0.12]

START_DATE = datetime(2019, 1, 1)
END_DATE = datetime(2024, 12, 31)


def weighted_choice(options, weights, rng):
    return rng.choices(options, weights=weights, k=1)[0]


def random_datetime(rng):
    delta_days = (END_DATE - START_DATE).days
    d = START_DATE + timedelta(days=rng.randint(0, delta_days))
    hour = rng.choices(
        range(24),
        weights=[2, 1, 1, 1, 1, 2, 4, 7, 9, 6, 5, 5, 6, 6, 5, 6, 7, 9, 8, 6, 5, 4, 3, 2],
        k=1,
    )[0]
    minute = rng.randint(0, 59)
    return d, f"{hour:02d}:{minute:02d}"


def casualties_for(severity, vehicles_involved, rng):
    base = {"Minor": 0, "Moderate": 0, "Severe": 1, "Fatal": 1}[severity]
    extra = rng.choices([0, 1, 2, 3], weights=[70, 20, 7, 3], k=1)[0]
    val = base + extra
    return min(val, vehicles_involved + 2)


def jitter(value, spread):
    return value + random.uniform(-spread, spread)


def generate(rows, out_path, seed=None):
    rng = random.Random(seed)
    city_names = list(CITIES.keys())

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    fields = [
        "accident_id", "city", "district", "date", "time", "year", "month", "day",
        "hour", "latitude", "longitude", "weather", "road_condition", "vehicle_type",
        "accident_type", "severity", "vehicles_involved", "casualties", "traffic_density",
    ]

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)

        for i in range(1, rows + 1):
            city = rng.choice(city_names)
            info = CITIES[city]
            district = rng.choice(info["districts"])
            d, time_str = random_datetime(rng)
            hour = int(time_str.split(":")[0])

            lat = round(jitter(info["lat"], 0.15), 6)
            lon = round(jitter(info["lon"], 0.15), 6)

            weather = weighted_choice(WEATHER_CONDITIONS, WEATHER_WEIGHTS, rng)
            road_condition = weighted_choice(ROAD_CONDITIONS, ROAD_WEIGHTS, rng)
            vehicle_type = weighted_choice(VEHICLE_TYPES, VEHICLE_WEIGHTS, rng)
            accident_type = weighted_choice(ACCIDENT_TYPES, ACCIDENT_TYPE_WEIGHTS, rng)

            # Severity skews higher in bad weather / bad road / night hours
            sev_weights = list(SEVERITY_WEIGHTS)
            if weather in ("Foggy", "Stormy", "Rainy"):
                sev_weights = [0.30, 0.30, 0.28, 0.12]
            if road_condition in ("Icy", "Flooded", "Potholed"):
                sev_weights = [w * 0.8 for w in sev_weights[:3]] + [sev_weights[3] * 1.5]
            if hour < 5 or hour > 22:
                sev_weights = [sev_weights[0] * 0.8, sev_weights[1], sev_weights[2] * 1.2, sev_weights[3] * 1.3]

            severity = weighted_choice(SEVERITY_LEVELS, sev_weights, rng)
            vehicles_involved = rng.choices([1, 2, 3, 4, 5], weights=[35, 40, 15, 7, 3], k=1)[0]
            casualties = casualties_for(severity, vehicles_involved, rng)
            traffic_density = weighted_choice(TRAFFIC_DENSITY, TRAFFIC_WEIGHTS, rng)

            writer.writerow([
                f"ACC{i:07d}", city, district, d.strftime("%Y-%m-%d"), time_str,
                d.year, d.month, d.day, hour, lat, lon, weather, road_condition,
                vehicle_type, accident_type, severity, vehicles_involved, casualties,
                traffic_density,
            ])

            if i % 50000 == 0:
                print(f"  ...generated {i:,} / {rows:,} rows")

    print(f"Done. Wrote {rows:,} synthetic rows to {out_path}")
    print("NOTE: This dataset is 100% synthetic demo data for coursework/testing only.")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic Smart City accident dataset.")
    parser.add_argument("--rows", type=int, default=100000, help="Number of rows to generate (default 100000)")
    parser.add_argument("--out", type=str, default="data/accidents.csv", help="Output CSV path")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    args = parser.parse_args()

    generate(args.rows, args.out, args.seed)


if __name__ == "__main__":
    main()
