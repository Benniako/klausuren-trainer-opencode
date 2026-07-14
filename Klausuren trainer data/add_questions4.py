"""Fügt 14 neue Fragen aus Statistik-Vorlesungen (Wahrscheinlichkeitsrechnung) hinzu."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "_data", "questions_validated.json")

with open(PATH, "r", encoding="utf-8") as f:
    QS = json.load(f)

def add(bank, q, opts, correct_idx, solution, source):
    QS[bank].append({"q": q, "o": opts, "c": correct_idx, "s": solution, "src": source})

# ============================================================
# MAWI2 - Wahrscheinlichkeitsrechnung (14 Fragen)
# ============================================================
add("mawi2",
    "Was besagt das Modell des Laplace-Experiments?",
    ["Endlich viele Urnen, ungleiches Eintreten", "Endlich viele Urnen, gleiches Eintreten", "Unendlich viele Urnen", "Nur für stetige Größen"],
    1, "Laplace-Experiment: Endlich viele, gleich wahrscheinliche Ergebnisse. P(A) = Anzahl Ereignisse / Gesamtzahl.", "Statistik Kap. 1")

add("mawi2",
    "Welche Eigenschaft hat der Laplace-Rand?",
    ["Ergebnisse sind unabhängig", "Gleiche Wahrscheinlichkeit für alle Elementarereignisse", "Nur für zwei Urnen", "Nur für Münzwürfe"],
    1, "Rand: Für jedes Ergebnis gilt gleiche Wahrscheinlichkeit (z.B. fairer Würfel: 1/6).", "Statistik Kap. 1")

add("mawi2",
    "Wann schließen sich zwei Ereignisse gegenseitig aus?",
    ["Wenn P(A ∩ B) = 1", "Wenn P(A ∪ B) = 0", "Wenn P(A ∩ B) = 0", "Wenn A = B"],
    2, "Ausschluss: Schnittmenge ist leer → P(A ∩ B) = 0.", "Statistik Kap. 1")

add("mawi2",
    "Was sagt die Vervollständigungsformel P(A̅) = 1 − P(A) aus?",
    ["Wahrscheinlichkeit von A ist stets 1", "Wahrscheinlichkeit eines Ereignisses + Komplement = 1", "P(A) = P(A̅)", "Nur bei Laplace gültig"],
    1, "P(A̅) = 1 − P(A). Komplementäre Wahrscheinlichkeit ergänzt sich zu 1.", "Statistik Kap. 3")

add("mawi2",
    "Wann gilt der Summensatz (Additionstheorem) P(A ∪ B) = P(A) + P(B)?",
    ["Immer", "Nur wenn A und B gleich sind", "Wenn A und B sich ausschließen (disjunkt)", "Wenn A ⊂ B"],
    2, "Ohne Schnittmenge (A ∩ B = 0) gilt: P(A ∪ B) = P(A) + P(B). Sonst: − P(A ∩ B).", "Statistik Kap. 3")

add("mawi2",
    "Was besagt die relative Häufigkeit?",
    ["Absolute Häufigkeit × Anzahl Messungen", "Absolute Häufigkeit / Anzahl Messungen", "Kumulierte Häufigkeit", "Häufigkeitsdichte"],
    1, "Relative Häufigkeit = absolute Häufigkeit / Gesamtanzahl (zwischen 0 und 1).", "Statistik Kap. 2")

add("mawi2",
    "Was ist die Verteilungsfunktion F(x)?",
    ["F(x) = P(X = x)", "F(x) = P(X ≤ x)", "F(x) = P(X ≥ x)", "F(x) = X · P(x)"],
    1, "Verteilungsfunktion F(x) = Wahrscheinlichkeit, dass Zufallsgröße X Wert ≤ x annimmt.", "Statistik Kap. 2")

add("mawi2",
    "Was gilt für die Verteilungsfunktion F(x)?",
    ["Kann Werte über 1 annehmen", "Monoton fallend", "Stetig, monoton wachsend, linkskontinuierlich", "F(x) = f(x)²"],
    2, "F(x) ist stetig, monoton wachsend, linkskontinuierlich. Werte zwischen 0 und 1.", "Statistik Kap. 2")

add("mawi2",
    "Was ist die Dichtefunktion f(x)?",
    ["Stetiges Gegenstück zur kumulierten Verteilung", "Häufigkeit pro Klasse", "Ein Histogramm", "Ein Balkendiagramm"],
    0, "Dichtefunktion f(x) ist das stetige Gegenstück zur kumulierten Verteilung, d.h. die Ableitung.", "Statistik Kap. 2")

add("mawi2",
    "Was ist die Aufzählungsmethode?",
    ["Nur Wahrscheinlichkeiten festlegen", "Für jedes Ereignis Wahrscheinlichkeit angeben", "Nur Laplace-Experimente", "Kein Aufschreiben der Verteilung nötig"],
    1, "Aufzählungsmethode: Verteilung in Tabelle, z.B. X={0,1,2}, P(X)={[Werte]}.", "Statistik Kap. 2")

add("mawi2",
    "Was gilt für die Summe aller Wahrscheinlichkeiten?",
    ["Summe = 0", "Summe = 1", "Summe > 1", "Summe beliebig"],
    1, "Σ P(X = xi) = 1 (Normierungsbedingung).", "Statistik Kap. 2")

add("mawi2",
    "Was sind die Wurzeln der Wahrscheinlichkeitsverteilung?",
    ["Mittelwert und Varianz", "Nullstellen, wo F(x) die x-Achse schneidet", "Maximalwerte der Dichte", "Häufigkeiten"],
    1, "Wurzeln: Stellen x, an denen F(x) = 0. Für Laplace z.B. bei x=0.", "Statistik Kap. 2")

add("mawi2",
    "Was ist die stetige Zufallsgröße?",
    ["Nur diskrete Werte annimmt", "Unendlich viele, abzählbare Werte annimmt", "Unabzählbar viele Werte annimmt (z.B. Messungen)", "Nur ganze Zahlen"],
    2, "Stetige Zufallsgrößen: unendlich viele, unabzählbare Werte (z.B. Länge, Gewicht).", "Statistik Kap. 2")

add("mawi2",
    "Was ist der Unterschied zwischen Zufallsgröße und Zufallsexperiment?",
    ["Kein Unterschied", "Zufallsexperiment = Prozess, Zufallsgröße = messbarer Ausgang des Prozesses", "Zufallsgröße ist immer größer", "Zufallsexperiment ist kleiner"],
    1, "Zufallsexperiment = Prozess (z.B. Würfeln), Zufallsgröße = Messgröße (z.B. Anzahl Würfe).", "Statistik Kap. 2")

# Speichern
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(QS, f, ensure_ascii=False, indent=2)

print("✅ Neue Fragen hinzugefügt:")
for bank in QS:
    print(f"  {bank}: {len(QS[bank])} Fragen")
total = sum(len(v) for v in QS.values())
print(f"\nTOTAL: {total} Fragen")
