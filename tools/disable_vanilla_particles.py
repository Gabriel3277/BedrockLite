
#!/usr/bin/env python3

import json
import re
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
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'

    def replace(match):
        value = match.group(0)
        if value.startswith("//") or value.startswith("/*"):
            return " "
        return value

    return re.sub(pattern, replace, source)


def main():
    if len(sys.argv) != 3:
        print("Uso: disable_vanilla_particles.py ORIGEM DESTINO")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print("ERRO: pasta de origem não encontrada.")
        return 2

    generated = 0
    skipped = 0
    errors = 0

    for path in sorted(source.rglob("*.json")):
        try:
            data = json.loads(
                remove_comments(path.read_text(encoding="utf-8-sig"))
            )

            effect = data.get("particle_effect")
            if not isinstance(effect, dict):
                skipped += 1
                continue

            components = effect.get("components", {})
            if not isinstance(components, dict):
                skipped += 1
                continue

            rate_names = [
                name for name in RATE_COMPONENTS
                if name in components
            ]

            if len(rate_names) != 1:
                skipped += 1
                continue

            rate_name = rate_names[0]
            rate_data = components[rate_name]

            if not isinstance(rate_data, dict):
                skipped += 1
                continue

            # Copia e altera somente os parâmetros de emissão.
            components[rate_name] = {
                **rate_data,
                **RATE_COMPONENTS[rate_name]
            }

            relative = path.relative_to(source)
            destination = output / relative
            destination.parent.mkdir(parents=True, exist_ok=True)

            destination.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8"
            )

            generated += 1

        except Exception as error:
            errors += 1
            print(f"ERRO: {path}: {error}")

    print(f"Overrides gerados: {generated}")
    print(f"Arquivos ignorados: {skipped}")
    print(f"Erros: {errors}")
    print(f"Destino: {output}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
