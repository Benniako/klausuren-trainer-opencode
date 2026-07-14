"""Fügt 14 neue Fragen aus Statistik-Vorlesungen (Statistische Schätzung & Konfidenzintervalle) hinzu."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "_data", "questions_validated.json")

with open(PATH, "r", encoding="utf-8") as f:
    QS = json.load(f)

def add(bank, q, opts, correct_idx, solution, source):
    QS[bank].append({"q": q, "o": opts, "c": correct_idx, "s": solution, "src": source})

# ============================================================
# MAWI2 - Statistische Schätzung & Konfidenzintervalle (14 Fragen)
# ============================================================
add("mawi2",
    "Was ist eine Punkt-Schätzung?",
    ["Ein Bereich für den wahren Wert", "Ein einzelner Schätzwert für einen Parameter", "Eine Hypothese", "Ein Konfidenzintervall"],
    1, "Punkt-Schätzung: Ein einzelner Schätzwert (z.B. x̄ als Schätzung für μ).", "Statistik Kap. 7")

add("mawi2",
    "Was ist ein Konfidenzintervall?",
    ["Ein Punkt", "Ein Bereich, in dem der wahre Parameter mit bestimmter Wahrscheinlichkeit liegt", "Ein Hypothesentest", "Ein Streuungsmaß"],
    1, "Konfidenzintervall: Intervall, in dem der wahre Parameter mit 1−α Wahrscheinlichkeit liegt.", "Statistik Kap. 7")

add("mawi2",
    "Was ist der Schätzer (Punkt-Schätzwert)?",
    ["Der wahre Parameter", "Der berechnete Wert aus der Stichprobe", "Der Konfidenzbereich", "Die Standardabweichung"],
    1, "Schätzer θ̂ = berechneter Wert aus Stichprobe (z.B. x̄ für μ).", "Statistik Kap. 7")

add("mawi2",
    "Was bedeutet 'Erwartungstreu' bei einem Schätzer?",
    ["Schätzer hat den wahren Wert immer genau getroffen", "Erwartungswert des Schätzers = wahrer Parameter", "Schätzer ist der Median", "Schätzer hat minimale Varianz"],
    1, "Erwartungstreu: E(θ̂) = θ. Im Mittel wird der wahre Wert getroffen.", "Statistik Kap. 7")

add("mawi2",
    "Was bedeutet 'konsistent' bei einem Schätzer?",
    ["Schätzer hat minimale Varianz", "Je größer die Stichprobe, desto genauer wird der Schätzer", "Schätzer ist erwartungstreu", "Schätzer ist immer der Median"],
    1, "Konsistent: Bei steigender Stichprobengröße n → Schätzer konvergiert gegen den wahren Wert.", "Statistik Kap. 7")

add("mawi2",
    "Was ist das Signifikanzniveau α?",
    ["Wahrscheinlichkeit, dass die Nullhypothese wahr ist", "Wahrscheinlichkeit, sie abzulehnen, obwohl sie wahr ist", "Wahrscheinlichkeit für korrekte Entscheidung", "Die Standardabweichung"],
    1, "α = P(H₀ ablehnen | H₀ wahr). Signifikanzfehler (Fehler 1. Art).", "Statistik Kap. 7")

add("mawi2",
    "Was besagt der zentrale Grenzwertsatz?",
    ["Jede Verteilung ist normalverteilt", "Mittelwerte von Stichproben sind annähernd normalverteilt (bei großem n)", "Die Varianz ist immer 1", "Median = Mittelwert"],
    1, "Zentraler Grenzwertsatz: Bei großem n ist die Verteilung des Stichprobenmittels annähernd normal.", "Statistik Kap. 7")

add("mawi2",
    "Welche Formel hat das 95%-Konfidenzintervall für μ (σ bekannt)?",
    ["μ̂ ± σ · z₀,₉₇₅", "μ̂ ± σ · √n", "μ̂ ± σ · z₀,₀₂₅", "μ̂ · z₀,₉₇₅"],
    0, "CI(μ) = x̄ ± σ · z₀,₉₇₅ = x̄ ± 1,96 · σ (bei 95% Sicherheit).", "Statistik Kap. 7")

add("mawi2",
    "Was ist der Unterschied zwischen z-Verteilung und t-Verteilung?",
    ["Kein Unterschied", "z: σ bekannt, t: σ unbekannt (geschätzt durch s)", "t ist immer normalverteilt", "z ist breiter als t"],
    1, "z-Verteilung: σ bekannt. t-Verteilung: σ unbekannt, geschätzt durch s. t ist breiter als z.", "Statistik Kap. 7")

add("mawi2",
    "Was passiert, wenn das Konfidenzniveau von 95% auf 99% erhöht wird?",
    ["Intervall wird schmaler", "Intervall wird breiter", "Intervall bleibt gleich", "Schätzer ändert sich"],
    1, "Höheres Konfidenzniveau → größeres z → breiteres Intervall.", "Statistik Kap. 7")

add("mawi2",
    "Was ist ein Hypothesentest?",
    ["Ein Schätzverfahren", "Eine Methode zur Entscheidung zwischen zwei konkurrierenden Annahmen", "Ein Konfidenzintervall", "Ein Streuungsmaß"],
    1, "Hypothesentest: Statistische Entscheidung zwischen H₀ (Nullhypothese) und H₁ (Alternativhypothese).", "Statistik Kap. 7")

add("mawi2",
    "Was ist der p-Wert?",
    ["Die Wahrscheinlichkeit für H₀", "Wahrscheinlichkeit, bei Gültigkeit von H₀ ein至少 so extremes Ergebnis zu erhalten", "Die Wahrscheinlichkeit für H₁", "Die Standardabweichung"],
    1, "p-Wert = P(Teststatistik ≥ beobachteter Wert | H₀). Kleiner p-Wert → Against H₀.", "Statistik Kap. 7")

add("mawi2",
    "Was ist ein beidseitiger Test?",
    ["Nur große Werte werden getestet", "Nur kleine Werte werden getestet", "Große und kleine Abweichungen werden getestet", "Kein Test"],
    2, "Beidseitiger Test: H₁: μ ≠ μ₀. Große UND kleine Abweichungen werden geprüft.", "Statistik Kap. 7")

add("mawi2",
    "Was ist ein Links-Test?",
    ["Beidseitiger Test", "Linksseitiger Test: nur kleine Werte werden getestet (H₁: μ < μ₀)", "Nur große Werte", "Nur Median"],
    1, "Links-Test: H₁: μ < μ₀. Prüft ob Parameter kleiner als Hypothese.", "Statistik Kap. 7")

# Speichern
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(QS, f, ensure_ascii=False, indent=2)

print("✅ Neue Fragen hinzugefügt:")
for bank in QS:
    print(f"  {bank}: {len(QS[bank])} Fragen")
total = sum(len(v) for v in QS.values())
print(f"\nTOTAL: {total} Fragen")
