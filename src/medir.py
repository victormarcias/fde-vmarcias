"""Corre 5 consultas sintéticas e imprime la tabla de medición."""

from dotenv import load_dotenv

from motor import procesar

CONSULTAS = [
    "Hola, quiero un turno con psicología el martes a la tarde.",
    "¿Atienden por OSDE? ¿Cuánto sale el copago de psiquiatría?",
    "No voy a poder ir el jueves, ¿me cancelan el turno?",
    "eso de la otra vez, lo del papel, ¿al final cómo era?",
    "¿Me recomiendan una pizzería cerca del centro?",
]


def main() -> None:
    load_dotenv()
    print("| # | Consulta | ¿Validó? | Tokens (in / out) "
          "| Costo USD | Latencia ms |")
    print("|---|---|---|---|---|---|")
    medidas: list[tuple[int, int, float, float]] = []
    for n, consulta in enumerate(CONSULTAS, start=1):
        r = procesar(f"C-{n:04d}", consulta)
        if "error" in r and r["error"]["tipo"] != "SalidaInvalida":
            raise SystemExit(f"Consulta {n}: {r['error']}")
        t = r["tokens"]
        valido = "Sí" if "salida" in r else "No"
        print(
            f"| {n} | {consulta} | {valido} "
            f"| {t['tokens_entrada']} / {t['tokens_salida']} "
            f"| {r['costo_usd']:.6f} | {r['latencia_ms']:.0f} |"
        )
        medidas.append((t["tokens_entrada"], t["tokens_salida"],
                        r["costo_usd"], r["latencia_ms"]))
    entrada, salida, costo, latencia = (
        sum(columna) / len(medidas) for columna in zip(*medidas)
    )
    print(f"| Promedio | | | {entrada:.0f} / {salida:.0f} "
          f"| {costo:.6f} | {latencia:.0f} |")


if __name__ == "__main__":
    main()
