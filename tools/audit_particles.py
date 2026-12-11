import json
import csv
import re
import sys
from pathlib import Path


def remove_comments(source):
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'

    def replace(match):
        value = match.group(0)
        if value.startswith("//") or value.startswith("/*"):
            return ""
        return value

    return re.sub(pattern, replace, source)


def main():
    if len(sys.argv) != 3:
        print("Uso: audit_particles.py ORIGEM SAIDA")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print("Pasta de partículas não encontrada.")
        return 2

    rows = []
    errors = []

    for file in sorted(source.rglob("*.json")):
        try:
            data = json.loads(
                remove_comments(file.read_text(encoding="utf-8"))
            )

            effect = data["particle_effect"]
            description = effect["description"]
            components = effect.get("components", {})

            rows.append({
                "file": str(file.relative_to(source)),
                "identifier": description.get("identifier", ""),
                "format_version": data.get("format_version", ""),
                "emitters": ";".join(
                    name for name in components
                    if name.startswith("minecraft:emitter_rate_")
                ),
                "lifetime": ";".join(
                    name for name in components
                    if "lifetime" in name
                ),
                "renderers": ";".join(
                    name for name in components
                    if "renderer" in name
                ),
                "components": ";".join(components.keys()),
                "events": ";".join(
                    effect.get("events", {}).keys()
                )
            })

        except Exception as error:
            errors.append(f"{file}: {error}")

    output.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "file", "identifier", "format_version",
        "emitters", "lifetime", "renderers",
        "components", "events"
    ]

    with output.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Partículas analisadas: {len(rows)}")
    print(f"Erros: {len(errors)}")
    print(f"Relatório: {output}")

    for error in errors:
        print("ERRO:", error)

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
