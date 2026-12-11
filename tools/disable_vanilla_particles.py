#!/usr/bin/env python3
"""Generate zero-emission overrides for Mojang Bedrock particle definitions.

Usage:
  python tools/disable_vanilla_particles.py SOURCE_PARTICLES OUTPUT_PARTICLES
"""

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


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "Uso: python tools/disable_vanilla_particles.py "
            "PASTA_ORIGINAL PASTA_DE_SAIDA"
        )
        return 2

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])

    if not source.is_dir():
        print(f"ERRO: pasta de origem não encontrada: {source}")
        return 2

    output.mkdir(parents=True, exist_ok=True)

    generated = 0
    errors = []

    for path in sorted(source.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            effect = data["particle_effect"]
            description = effect["description"]
            identifier = description["identifier"]
            render = description["basic_render_parameters"]
            components = effect.get("components", {})

            rate_names = [
                name for name in RATE_COMPONENTS
                if name in components
            ]

            if len(rate_names) != 1:
                raise ValueError(
                    f"esperado exatamente 1 componente de emissão; "
                    f"encontrados: {rate_names}"
                )

            rate_name = rate_names[0]

            # A versão 1.10.0 contém os componentes de taxa usados aqui.
            # O override mantém o identificador e os parâmetros básicos
            # de renderização, mas emite zero partículas.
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

            destination = output / path.name
            destination.write_text(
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

