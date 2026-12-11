#!/usr/bin/env python3
"""Generate zero-emission overrides from Mojang Bedrock particle definitions."""

import json
import sys
from pathlib import Path

RATE_COMPONENTS = {
    "minecraft:emitter_rate_instant": {"num_particles": 0},
    "minecraft:emitter_rate_manual": {"max_particles": 0},
    "minecraft:emitter_rate_steady": {
        "spawn_rate": 0,
        "max_particles": 0,
    },
}


def remove_line_comments(source: str) -> str:
    """Remove // comments outside JSON strings."""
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
        if char == "/" and i + 1 < len(source) and source[i + 1] == "/":
            while i < len(source) and source[i] not in "\r\n":
                i += 1
            continue
        result.append(char)
        i += 1
    return "".join(result)


def main() -> int:
    if len(sys.argv) != 3:
        print("Uso: python tools/disable_vanilla_particles.py PASTA_ORIGINAL PASTA_SAIDA")
        return 2

    source, output = map(Path, sys.argv[1:])
    if not source.is_dir():
        print(f"ERRO: pasta de origem não encontrada: {source}")
        return 2

    output.mkdir(parents=True, exist_ok=True)
    generated = 0
    errors = []

    for path in sorted(source.rglob("*.json")):
        try:
            data = json.loads(remove_line_comments(path.read_text(encoding="utf-8")))
            effect = data["particle_effect"]
            description = effect["description"]
            identifier = description["identifier"]
            render = description["basic_render_parameters"]
            components = effect.get("components", {})
            rate_names = [name for name in RATE_COMPONENTS if name in components]

            if len(rate_names) != 1:
                raise ValueError(
                    f"esperado exatamente 1 componente de emissão; encontrados: {rate_names}"
                )

            rate_name = rate_names[0]
            override = {
                "format_version": "1.10.0",
                "particle_effect": {
                    "description": {
                        "identifier": identifier,
                        "basic_render_parameters": render,
                    },
                    "components": {
                        rate_name: RATE_COMPONENTS[rate_name]
                    },
                },
            }
            (output / path.name).write_text(
                json.dumps(override, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            generated += 1
        except Exception as error:
            errors.append(f"{path.name}: {error}")

    print(f"Overrides gerados: {generated}")
    print(f"Arquivos com erro: {len(errors)}")
    print(f"Destino: {output}")
    for error in errors:
        print(f"ERRO: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
