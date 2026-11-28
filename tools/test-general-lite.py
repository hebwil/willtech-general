#!/usr/bin/env python3
"""Testes determinísticos da proposta Lite — NÃO são benchmark de modelo."""
import importlib.util
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LITE = ROOT / "opencode" / "AGENTS.lite.md"
BASE = ROOT / "opencode" / "AGENTS.md"
AUDIT = ROOT / "tools" / "auditar-general-lite-relatorio.py"

spec = importlib.util.spec_from_file_location("auditar_lite", AUDIT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

# Dados transcritos exclusivamente da tabela detalhada 04 do dossiê de 27/11.
# Não substituem JSONL e árvore de sessões originais.
EVIDENCE_ROWS = [
    ("t01", 1, 11283, 35159, 101, 151),
    ("t02", 3, 72941, 332679, 226, 428),
    ("t03", 3, 15636, 17505, 132, 126),
    ("t04", 1, 4941, 71985, 51, 282),
    ("t05", 1, 10640, 100840, 129, 324),
    ("t06", 3, 13664, 77324, 14, 157),
    ("t07", 1, 14093, 27658, 29, 128),
    ("t08", 3, 17433, 155439, 102, 604),
    ("t10", 1, 105293, 140687, 376, 653),
]

class LitePolicyTests(unittest.TestCase):
    def test_lite_is_under_3kb_and_explicitly_opt_in(self):
        raw = LITE.read_bytes()
        self.assertLess(len(raw), 3 * 1024)
        text = raw.decode("utf-8")
        self.assertIn("OPT-IN", text)
        self.assertIn("NÃO HOMOLOGADO", text)
        self.assertIn("Não delegar", text)
        self.assertIn("sandbox", text)

    def test_original_open_code_policy_is_unchanged(self):
        # Git blob hash do AGENTS.md registrado na main do commit bd204961.
        sha = subprocess.check_output(
            ["git", "hash-object", str(BASE)], cwd=ROOT, text=True
        ).strip()
        self.assertEqual(sha, "386b6e55b490d6889382c4da58adcb4b40a8f57e")

    def test_lite_is_not_automatically_installed(self):
        installers = [
            ROOT / "tools" / "willtech-install.sh",
            ROOT / "tools" / "willtech-install.ps1",
        ]
        for installer in installers:
            with self.subTest(installer=installer.name):
                self.assertNotIn("AGENTS.lite.md", installer.read_text(encoding="utf-8"))

    def test_no_forced_delegation_trigger_in_lite(self):
        text = LITE.read_text(encoding="utf-8").lower()
        self.assertNotIn("a primeira ação deve", text)
        self.assertNotIn("3 ou mais arquivos", text)
        self.assertIn("não delegar", text)
        self.assertIn("direto por padrão", text)

class AuditTests(unittest.TestCase):
    def sample_report(self):
        lines = ["## 04 — Comparação A/B detalhada",
                 "| Teste | n | In A | In B | Δ | Tempo A | Tempo B | Δ |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for tid, n, a, b, sec_a, sec_b in EVIDENCE_ROWS:
            a_fmt = f"{a:,}".replace(",", ".")
            b_fmt = f"{b:,}".replace(",", ".")
            lines.append(
                f"| {tid} desenvolvimento | {n} | {a_fmt} | {b_fmt} | +? | "
                f"{sec_a} s | {sec_b} s | +? |"
            )
        lines.append("## 05 — Ablação")
        return "\n".join(lines)

    def test_weighted_recalculation_from_report_table(self):
        rows = audit.parse_report(self.sample_report())
        summary = audit.summarize(rows)
        self.assertEqual(summary["execucoes_por_braco"], 17)
        self.assertEqual(summary["tokens_a_media"], 29721.88)
        self.assertEqual(summary["tokens_b_media"], 125010.0)
        self.assertEqual(summary["tokens_aumento_pct"], 320.6)
        self.assertEqual(summary["tempo_a_media_s"], 124.0)
        self.assertEqual(summary["tempo_b_media_s"], 322.53)
        self.assertEqual(summary["tempo_aumento_pct"], 160.1)
        self.assertIn("NÃO é validação", summary["limite"])

    def test_missing_data_fails_closed(self):
        with self.assertRaises(ValueError):
            audit.parse_report("relatório sem seção 04")
        incomplete = self.sample_report().replace("| t10 desenvolvimento", "| removido")
        with self.assertRaises(ValueError):
            audit.parse_report(incomplete)

    def test_duplicates_fail_closed(self):
        duplicated = self.sample_report().replace("| t10 desenvolvimento", "| t01 desenvolvimento")
        with self.assertRaises(ValueError):
            audit.parse_report(duplicated)

if __name__ == "__main__":
    unittest.main(verbosity=2)
