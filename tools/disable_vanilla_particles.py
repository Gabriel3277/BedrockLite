#!/usr/bin/env python3

import json
import sys
from pathlib import Path

RATE_COMPONENTS = {
    "minecraft:emitter_rate_instant": {
        "num_particles": 0
    },
    "minecraft:emitter_rate_manual": {
        "max_particles": 0
    },
    "minecraft:emitter_rate_steady": {
        "spawn_rate": 0,
        "max_particles": 0
    },
}


def remove_comments(source):
    result = []
    in_string = False
    escaped = False
    i = 0

    while i < len(source):
        char = source[i]

        if in_string:
            result.append(char)

            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False

            i += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            i += 1
            continue

        if source[i:i + 2] == "//":
            while i < len(source) and source[i] not in "\r\n":
                i += 1
            continue

        result.append(char)
        i += 1

    return "".join(result)


def main():
    if len(sys.argv) != 3:
        print("Uso: script.py PASTA_ORIGINAL PASTA_SAIDA")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print("Pasta de origem não encontrada.")
        return 2

    generated = 0
    skipped = 0

    for path in sorted(source.rglob("*.json")):
        try:
            data = json.loads(
                remove_comments(path.read_text(encoding="utf-8"))
            )

            effect = data["particle_effect"]
            components = effect.get("components", {})

            rate_names = [
                name for name in RATE_COMPONENTS
                if name in components
            ]

            if len(rate_names) != 1:
                skipped += 1
                continue

            rate_name = rate_names[0]

            # Preserva todos os componentes originais.
            components[rate_name].update(
                RATE_COMPONENTS[rate_name]
            )

            # Preserva a estrutura de pastas original.
            relative_path = path.relative_to(source)
            destination = output / relative_path

            destination.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            destination.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8"
            )

            generated += 1

        except Exception as error:
            print(f"ERRO em {path}: {error}")
            return 1

    print(f"Overrides gerados: {generated}")
    print(f"Arquivos ignorados: {skipped}")
    print(f"Destino: {output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
