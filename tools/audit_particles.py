
import json
import csv
import sys
from pathlib import Path

source = Path(sys.argv[1])
output = Path(sys.argv[2])

rows = []
errors = []

for file in sorted(source.glob("*.json")):
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
        effect = data["particle_effect"]
        identifier = effect["description"]["identifier"]

        components = effect.get("components", {})
        emitters = [
            key for key in components
            if key.startswith("minecraft:emitter_rate_")
        ]

        rows.append({
            "file": file.name,
            "identifier": identifier,
            "format_version": data.get("format_version", ""),
            "emitters": ";".join(emitters)
        })

    except Exception as error:
        errors.append(f"{file.name}: {error}")

output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="", encoding="utf-8") as csvfile:
    fields = ["file", "identifier", "format_version", "emitters"]
    writer = csv.DictWriter(csvfile, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Partículas analisadas: {len(rows)}")
print(f"Arquivos com erro: {len(errors)}")
print(f"Relatório: {output}")

for error in errors:
    print("ERRO:", error)
