
import json
import csv
import re
import sys
from pathlib import Path


FIELDS = [
    "file",
    "identifier",
    "format_version",
    "emitters",
    "lifetime",
    "renderers",
    "components",
    "events",
]


def remove_comments(source):
    """Remove comentários JSONC sem alterar textos entre aspas."""
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'

    def replace(match):
        value = match.group(0)

        if value.startswith("//") or value.startswith("/*"):
            return " "

        return value

    return re.sub(pattern, replace, source)


def join_names(items):
    return ";".join(sorted(items))


def analyze_particle(file, source):
    text = file.read_text(encoding="utf-8-sig")
    data = json.loads(remove_comments(text))

    effect = data.get("particle_effect")
    if not isinstance(effect, dict):
        raise ValueError("particle_effect ausente ou inválido")

    description = effect.get("description", {})
    components = effect.get("components", {})
    events = effect.get("events", {})

    if not isinstance(components, dict):
        raise ValueError("components inválido")

    if not isinstance(events, dict):
        raise ValueError("events inválido")

    names = list(components.keys())

    return {
        "file": file.relative_to(source).as_posix(),
        "identifier": description.get("identifier", ""),
        "format_version": data.get("format_version", ""),
        "emitters": join_names(
            name for name in names
            if name.startswith("minecraft:emitter_rate_")
        ),
        "lifetime": join_names(
            name for name in names
            if "lifetime" in name
        ),
        "renderers": join_names(
            name for name in names
            if "particle_appearance_" in name
            or "particle_motion_" in name
        ),
        "components": join_names(names),
        "events": join_names(events.keys()),
    }


def main():
    if len(sys.argv) != 3:
        print("Uso: audit_particles.py ORIGEM SAIDA")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print(f"ERRO: pasta não encontrada: {source}")
        return 2

    files = sorted(source.rglob("*.json"))

    if not files:
        print("ERRO: nenhum arquivo JSON encontrado.")
        return 2

    rows = []
    errors = []

    for file in files:
        try:
            rows.append(analyze_particle(file, source))
        except Exception as error:
            errors.append(f"{file.relative_to(source)}: {error}")

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Arquivos encontrados: {len(files)}")
    print(f"Partículas analisadas: {len(rows)}")
    print(f"Erros: {len(errors)}")
    print(f"Relatório: {output}")

    for error in errors:
        print(f"ERRO: {error}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
