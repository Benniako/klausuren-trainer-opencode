"""Fügt 8 neue Fragen aus Mathematik (Grenzwerte) hinzu."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "_data", "questions_validated.json")

with open(PATH, "r", encoding="utf-8") as f:
    QS = json.load(f)

def add(bank, q, opts, correct_idx, solution, source):
    QS[bank].append({"q": q, "o": opts, "c": correct_idx, "s": solution, "src": source})

# ============================================================
# MAWI1 - Grenzwerte (8 Fragen)
# ============================================================
add("mawi1",
    "Was besagt die Sequenz der harmonischen Zahlen?",
    ["Convergiert gegen 1", "Divergiert", "Convergiert gegen 0", "Convergiert gegen ∞"],
    1, "Harmonische Zahlen divergieren: 1 + 1/2 + 1/3 + 1/4 + ... → ∞ (langsam).", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was passiert bei der Sequenz (1+1/n)^n?",
    ["Divergiert nach ∞", "Convergiert gegen e (Euler-Zahl)", "Convergiert gegen 1", "Oszilliert"],
    1, "lim (1+1/n)^n = e ≈ 2,71828. Fundamentalgrenzwert der Analysis.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was ist lim (n^2+n)/(n^2+1)?",
    ["0", "1", "∞", "2"],
    1, "Höchste Potenz = 2, Koeffizienten 1/1 = 1. Grenzwert = 1.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was passiert mit lim sqrt(n+1) − sqrt(n)?",
    ["→ 0", "→ 1", "→ ∞", "Oszilliert"],
    0, "Rationalisieren: (n+1−n)/(sqrt(n+1)+sqrt(n)) = 1/(sqrt(n+1)+sqrt(n)) → 0.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was ist lim ((n+2)/(n+1))^n?",
    ["e", "1", "∞", "0"],
    0, "Umwandlung: ((n+1+1)/(n+1))^n = (1+1/(n+1))^n → e.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was besagt die Dreieck Ungleichung?",
    ["|a+b| > |a|+|b|", "|a+b| ≤ |a|+|b|", "|a−b| ≥ |a|−|b|", "|a·b| = |a|·|b|"],
    1, "Dreieck Ungleichung: |a+b| ≤ |a|+|b|. Verbindet Betrag und Addition.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was ist lim (sqrt(n^2+n) − n)?",
    ["0", "1/2", "∞", "1"],
    1, "Rationalisieren: n/(sqrt(n^2+n)+n) = 1/(sqrt(1+1/n)+1) → 1/2.", "MAWI1_1_2_2 - Grenzwerte")

add("mawi1",
    "Was ist lim (1−1/n)^n?",
    ["e", "1/e", "0", "∞"],
    1, "(1−1/n)^n = ((n−1)/n)^n → 1/e. Verwandter Grenzwert zu (1+1/n)^n.", "MAWI1_1_2_2 - Grenzwerte")

# Speichern
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(QS, f, ensure_ascii=False, indent=2)

print("✅ Neue Fragen hinzugefügt:")
for bank in QS:
    print(f"  {bank}: {len(QS[bank])} Fragen")
total = sum(len(v) for v in QS.values())
print(f"\nTOTAL: {total} Fragen")
