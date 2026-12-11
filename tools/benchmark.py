
import csv
import statistics
import sys

def analyze(path):
    with open(path, newline="") as file:
        rows = list(csv.DictReader(file))

    fps = [float(row["fps"]) for row in rows if float(row["fps"]) > 0]

    if len(fps) < 2:
        raise ValueError("Informe pelo menos duas medições válidas.")

    print("BedrockLite Benchmark")
    print("---------------------")
    print(f"Testes: {len(fps)}")
    print(f"FPS médio: {statistics.mean(fps):.2f}")
    print(f"FPS mediano: {statistics.median(fps):.2f}")
    print(f"FPS mínimo: {min(fps):.2f}")
    print(f"FPS máximo: {max(fps):.2f}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python benchmark.py resultados.csv")
        sys.exit(1)

    analyze(sys.argv[1])
