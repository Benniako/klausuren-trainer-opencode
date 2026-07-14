"""Fügt 12 neue Fragen aus Statistik-Vorlesungen (Maße der zentralen Tendenz und Streuung) hinzu."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "_data", "questions_validated.json")

with open(PATH, "r", encoding="utf-8") as f:
    QS = json.load(f)

def add(bank, q, opts, correct_idx, solution, source):
    QS[bank].append({"q": q, "o": opts, "c": correct_idx, "s": solution, "src": source})

# ============================================================
# MAWI2 - Maße der zentralen Tendenz & Streuung (12 Fragen)
# ============================================================
add("mawi2",
    "Welche drei Maße der zentralen Tendenz gibt es?",
    ["Mittelwert, Modalwert, Median", "Varianz, Standardabweichung, Spannweite", "Maximalwert, Minimalwert, Spannweite", "Quantil, Perzentil, Quartil"],
    0, "Lageparameter: arithmetisches Mittel, Modalwert (Häufigster Wert), Median (Mittelwert der 1. Hälfte).", "Statistik Kap. 4")

add("mawi2",
    "Was ist der Modalwert?",
    ["Der mittlere Wert", "Der häufigste Wert in der Verteilung", "Der kleinste Wert", "Der größte Wert"],
    1, "Modalwert = Wert mit größter Häufigkeit (Häufigste Wert).", "Statistik Kap. 4")

add("mawi2",
    "Was ist der Median?",
    ["Mittelwert aller Werte", "Wert, der die Daten in zwei gleiche Hälften teilt", "Wert mit größter Häufigkeit", "Mittlerer Wert der Quadrate"],
    1, "Median: Wert, der die Daten in zwei Hälften teilt. Bei gerader Zahl: Mittelwert der beiden mittleren Werte.", "Statistik Kap. 4")

add("mawi2",
    "Was gilt für den Median bei symmetrischer Verteilung?",
    ["Median = Mittelwert", "Median < Mittelwert", "Median > Mittelwert", "Keine Beziehung"],
    0, "Bei symmetrischer Verteilung (z.B. Gaussglocke): Median = arithmetisches Mittel.", "Statistik Kap. 4")

add("mawi2",
    "Wie berechnet man den arithmetischen Mittelwert?",
    ["Summe aller Werte × Anzahl", "Summe aller Werte / Anzahl", "Produkt aller Werte / Anzahl", "Wurzel aus Summe der Quadrate"],
    1, "x̄ = (Σxi) / N. Mittelwert = Summe / Anzahl.", "Statistik Kap. 4")

add("mawi2",
    "Was ist der Unterschied zwischen arithmetischem und geometrischem Mittelwert?",
    ["Kein Unterschied", "Arithmetisch = Summe/Anzahl, geometrisch = Wurzel aus Produkt", "Geometrisch ist immer größer", "Geometrisch nur für Ganzzahlen"],
    1, "Geometrisch: n-ter Wurzel aus (Produkt aller Werte). Wird bei Veränderungen über mehrere Perioden verwendet.", "Statistik Kap. 4")

add("mawi2",
    "Was ist eine Varianz?",
    ["Mittlerer quadratischer Abstand vom Mittelwert", "Mittlerer Abstand vom Mittelwert", "Quadrat der Standardabweichung", "Differenz zwischen Maximum und Minimum"],
    0, "Varianz σ² = Σ(xi − x̄)² / N. Maß für Streuung um den Mittelwert.", "Statistik Kap. 5")

add("mawi2",
    "Was ist die Standardabweichung?",
    ["Varianz × 2", "Wurzel aus der Varianz", "Quadrat der Varianz", "Differenz der Quadrate"],
    1, "Standardabweichung σ = √σ². Hat gleiche Einheit wie die Messwerte.", "Statistik Kap. 5")

add("mawi2",
    "Was ist die Spannweite?",
    ["Mittlerer Abstand vom Mittelwert", "Differenz zwischen Maximum und Minimum", "Summe aller Werte", "Anzahl der Werte"],
    1, "Spannweite = Max − Min. Einfachstes Streuungsmaß.", "Statistik Kap. 5")

add("mawi2",
    "Was ist ein Quantil?",
    ["Ein Maß für zentrale Tendenz", "Ein Punkt, der die Daten in bestimmte Prozentsätze teilt", "Ein Maß für Streuung", "Ein Maß für Schiefe"],
    1, "Quantil: Punkt, der Daten in definierte Prozentsätze teilt (z.B. Median = 50%-Quantil).", "Statistik Kap. 5")

add("mawi2",
    "Was gilt für die Varianz bei unabhängigen Zufallsgrößen?",
    ["Varianz(A+B) = Varianz(A) × Varianz(B)", "Varianz(A+B) = Varianz(A) + Varianz(B)", "Varianz(A+B) = Varianz(A) − Varianz(B)", "Varianz(A+B) = Varianz(A) / Varianz(B)"],
    1, "Additionstheorem der Varianz: σ²(A+B) = σ²(A) + σ²(B) bei Unabhängigkeit.", "Statistik Kap. 5")

add("mawi2",
    "Was ist der Variationskoeffizient?",
    ["Varianz × Mittelwert", "Standardabweichung / Mittelwert (relatives Streuungsmaß)", "Quadrat des Mittelwerts", "Differenz der Quadrate"],
    1, "Variationskoeffizient = σ / x̄. Relatives Streuungsmaß, dimensionslos.", "Statistik Kap. 5")

# Speichern
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(QS, f, ensure_ascii=False, indent=2)

print("✅ Neue Fragen hinzugefügt:")
for bank in QS:
    print(f"  {bank}: {len(QS[bank])} Fragen")
total = sum(len(v) for v in QS.values())
print(f"\nTOTAL: {total} Fragen")
