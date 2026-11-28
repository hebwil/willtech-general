#!/usr/bin/env python3
"""Confere apenas a aritmética da Seção 04 do dossiê. Não verifica logs brutos.

Uso: python tools/auditar-general-lite-relatorio.py relatorio.md [--json]
"""
import argparse
import json
import re
from pathlib import Path

ROW = re.compile(
    r"^\|\s*(t\d{2})\s+[^|]*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)"
    r"\s*\|[^|]*\|\s*(\d+)\s*s\s*\|\s*(\d+)\s*s\s*\|"
)

def parse_report(markdown):
    start = "## 04 — Comparação A/B detalhada"
    if start not in markdown:
        raise ValueError("Seção 04 não encontrada; não usar outra tabela por aproximação.")
    section = markdown.split(start, 1)[1].split("## 05 —", 1)[0]
    rows = []
    for line in section.splitlines():
        match = ROW.match(line)
        if match:
            test, count, a, b, seconds_a, seconds_b = match.groups()
            rows.append({
                "teste": test,
                "repeticoes_por_braco": int(count),
                "tokens_a": int(a.replace(".", "")),
                "tokens_b": int(b.replace(".", "")),
                "tempo_a_s": int(seconds_a),
                "tempo_b_s": int(seconds_b),
            })
    if len(rows) != 9 or len({r["teste"] for r in rows}) != 9:
        raise ValueError("Esperadas 9 linhas de tarefas únicas na tabela 04.")
    if any(row["repeticoes_por_braco"] <= 0 or row["tokens_a"] <= 0 for row in rows):
        raise ValueError("Valores inválidos de repetições ou tokens do controle.")
    return rows

def summarize(rows):
    n = sum(row["repeticoes_por_braco"] for row in rows)
    if n < 1:
        raise ValueError("Nenhuma execução")
    def weighted(key):
        return sum(row["repeticoes_por_braco"] * row[key] for row in rows) / n
    a, b, sec_a, sec_b = (weighted(k) for k in
                          ("tokens_a", "tokens_b", "tempo_a_s", "tempo_b_s"))
    if sec_a <= 0:
        raise ValueError("Tempo controle inválido")
    return {
        "tarefas": len(rows),
        "execucoes_por_braco": n,
        "tokens_a_media": round(a, 2),
        "tokens_b_media": round(b, 2),
        "tokens_aumento_pct": round(100 * (b / a - 1), 2),
        "tempo_a_media_s": round(sec_a, 2),
        "tempo_b_media_s": round(sec_b, 2),
        "tempo_aumento_pct": round(100 * (sec_b / sec_a - 1), 2),
        "limite": "Aritmética da tabela 04; NÃO é validação dos JSONL/DB originais.",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("relatorio", help="Arquivo markdown do dossiê")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = summarize(parse_report(Path(args.relatorio).read_text(encoding="utf-8")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("AUDITORIA ARITMÉTICA DA TABELA 04")
        for k, value in result.items():
            print(f"{k}: {value}")
        print("Resumo publicado (+273%/+135%) usa agregação divergente; conferir logs brutos.")

if __name__ == "__main__":
    main()
