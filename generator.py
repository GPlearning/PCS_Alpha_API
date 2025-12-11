import os
import json
import re

RAW_DIR = "raw_specs"
DB_OUT = "generated_db"
API_OUT = "generated_api"


# -----------------------
# 🔵 NAME NORMALIZER
# -----------------------
def normalize_name(name: str) -> str:
    name = name.lower()

    # remove brand words
    name = name.replace("amd", "")
    name = name.replace("radeon", "")
    name = name.replace("nvidia", "")
    name = name.replace("geforce", "")
    name = name.replace("intel", "")
    name = name.replace("graphics", "")

    # remove symbols
    name = re.sub(r'[()\[\]]', '', name)

    # remove double spaces
    name = re.sub(r'\s+', ' ', name)

    return name.strip()


# -----------------------
# 🔵 SAFE FILENAME BUILDER
# -----------------------
def safe_filename(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '_', text)
    text = text.strip("_")
    return text + ".json"


# -----------------------
# 🔵 LOAD RAW DATA
# -----------------------
def load_raw_specs():
    all_specs = []
    for fn in os.listdir(RAW_DIR):
        if fn.endswith(".json"):
            path = os.path.join(RAW_DIR, fn)
            with open(path, "r", encoding="utf-8") as f:
                try:
                    all_specs += json.load(f)
                except Exception as e:
                    print(f"Error loading {fn}: {e}")
    return all_specs


# -----------------------
# 🔵 UNIFY DATABASE
# -----------------------
def build_unified_db(raw):
    db = {}

    for gpu in raw:
        name = gpu.get("name", "").strip()
        if not name:
            continue

        normalized = normalize_name(name)

        db[normalized] = {
            "display_name": name,
            "architecture": gpu.get("architecture"),
            "vram_gb": gpu.get("vram_gb") or gpu.get("vram") or None,
            "bus": gpu.get("bus") or gpu.get("bus_interface"),
            "memory_type": gpu.get("memory_type"),
            "shaders": gpu.get("shaders"),
            "tdp": gpu.get("tdp"),
            "boost_clock": gpu.get("boost_clock")
        }

    return db


# -----------------------
# 🔵 SAVE UNIFIED DB
# -----------------------
def save_unified_db(db):
    os.makedirs(DB_OUT, exist_ok=True)
    out_path = os.path.join(DB_OUT, "gpu_db.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)
    print("✔ Unified GPU database saved!")


# -----------------------
# 🔵 GENERATE REST API FILES
# -----------------------
def generate_rest_api(db):
    os.makedirs(f"{API_OUT}/gpu", exist_ok=True)

    index_list = []

    for norm_name, spec in db.items():
        filename = safe_filename(norm_name)
        file_path = f"{API_OUT}/gpu/{filename}"

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=2)

        index_list.append(norm_name)

    # Create index.json
    with open(f"{API_OUT}/index.json", "w", encoding="utf-8") as f:
        json.dump({"gpus": index_list}, f, indent=2)

    print("✔ REST API files generated!")


# -----------------------
# 🔵 MAIN PIPELINE
# -----------------------
def main():
    print("🚀 Loading raw GPU specs...")
    raw = load_raw_specs()

    print("🔄 Building unified database...")
    db = build_unified_db(raw)

    print("💾 Saving gpu_db.json...")
    save_unified_db(db)

    print("🌐 Generating REST API endpoints...")
    generate_rest_api(db)

    print("\n🎉 All Done! Your GPU API is ready!\n")


if __name__ == "__main__":
    main()
