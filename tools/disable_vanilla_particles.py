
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
    }
}


def remove_comments(source):
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'

    def replace(match):
        value = match.group(0)
        return " " if value.startswith(("//", "/*")) else value

    return re.sub(pattern, replace, source)


def main():
    if len(sys.argv) != 3:
        print("Uso: disable_vanilla_particles.py ORIGEM DESTINO")
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print("Pasta de partículas não encontrada.")
        return 2

    changed = 0
    errors = 0

    for file in source.rglob("*.json"):
        try:
            data = json.loads(
                remove_comments(file.read_text(encoding="utf-8-sig"))
            )

            effect = data.get("particle_effect", {})
            components = effect.get("components", {})

            if not isinstance(components, dict):
                raise ValueError("components inválido")

            modified = False

            for component, values in RATE_COMPONENTS.items():
                if component not in components:
                    continue

                settings = components[component]

                if not isinstance(settings, dict):
                    continue

                for key, value in values.items():
                    if key in settings and settings[key] != value:
                        settings[key] = value
                        modified = True

            if modified:
                destination = output / file.relative_to(source)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(
                    json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8"
                )
                changed += 1

        except Exception as error:
            errors += 1
            print(f"ERRO {file}: {error}")

    print(f"Arquivos otimizados: {changed}")
    print(f"Erros: {errors}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
