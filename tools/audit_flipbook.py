
import json
import sys
from pathlib import Path

def audit(path):
    file = Path(path)

    if not file.exists():
        print("Arquivo não encontrado:", file)
        return

    data = json.loads(file.read_text(encoding="utf-8"))

    if not isinstance(data, list):
        raise ValueError("Esperado um JSON com uma lista na raiz.")

    print("BEDROCKLITE - FLIPBOOK AUDIT")
    print("============================")
    print("Animações encontradas:", len(data))

    for item in data:
        name = item.get("flipbook_texture", "unknown")
        ticks = item.get("ticks_per_frame", "padrão")
        frames = len(item.get("frames", []))

        print(f"{name} | ticks: {ticks} | frames: {frames}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python audit_flipbook.py flipbook_textures.json")
        sys.exit(1)

    audit(sys.argv[1])
