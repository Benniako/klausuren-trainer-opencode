"""Fügt 10 neue Fragen aus Statistik-Vorlesungen (Mengenlehre) hinzu."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "_data", "questions_validated.json")

with open(PATH, "r", encoding="utf-8") as f:
    QS = json.load(f)

def add(bank, q, opts, correct_idx, solution, source):
    QS[bank].append({"q": q, "o": opts, "c": correct_idx, "s": solution, "src": source})

# ============================================================
# MAWI2 - Mengenlehre (10 Fragen)
# ============================================================
add("mawi2",
    "Was gilt für Mengen? (Grundregel)",
    ["Grobe Zuordnung reicht", "Die Zuordnung muss eindeutig sein", "Nur Zahlenmengen sind erlaubt", "Mengen dürfen leer sein"],
    1, "Bei Mengen muss die Zuordnung eindeutig sein. Es gibt keine 'fast' Mengen.", "Statistik Kap. 1")

add("mawi2",
    "Was beschreibt das Eulersche Diagramm?",
    ["Nur Daten aus drei Gruppen", "Mengen als Flächen in einem Rechteck", "Ein Balkendiagramm der Häufigkeiten", "Nur Urnenmodelle"],
    1, "Eulersche Diagramme zeigen Zusammenhänge von Mengen, z.B. Venn mit Kreisen oder Flächen im Rechteck.", "Statistik Kap. 1")

add("mawi2",
    "Wie viele Urnen sind mindestens nötig, um 2 verschiedene Ereignisse zu erzeugen?",
    ["3", "2", "1", "4"],
    1, "Mindestens 2 Urnen: Ereignis E1 und E2 (z.B. rot/blau) erzeugen.", "Statistik Kap. 1")

add("mawi2",
    "Was ist eine Teilmenge (A ⊂ B)?",
    ["A enthält mehr Elemente als B", "Alle Elemente von A sind auch Elemente von B", "A und B sind gleich", "A ist leer und B nicht"],
    1, "A ⊂ B: Jedes Element aus A ist auch in B. Teilmenge mit ≡: Teilmenge und evtl. gleich.", "Statistik Kap. 1")

add("mawi2",
    "Was ist der Schnitt zweier Mengen A ∩ B?",
    ["Enthält Elemente aus A oder B (oder beides)", "Enthält nur Elemente die in A und B sind", "Ist stets die leere Menge", "Enthält alle Elemente von A und B"],
    1, "Schnitt A ∩ B = Menge der Elemente, die A UND B gemeinsam haben.", "Statistik Kap. 1")

add("mawi2",
    "Was beschreibt das Komplement (A̅ oder A')?",
    ["Elemente in A", "Elemente, die NICHT in A sind", "Elemente in A und B", "Die leere Menge"],
    1, "Komplement = Menge der Elemente der Gesamtmenge, die NICHT in der betrachteten Menge sind.", "Statistik Kap. 1")

add("mawi2",
    "Was sagt der Satz von Bayes aus?",
    ["Ereignisse sind unabhängig", "Wie sich die Wahrscheinlichkeit ändert, wenn eine Voraussetzung fortfällt", "P(A) = P(B)", "Nur bei Urnen anwendbar"],
    1, "Satz von Bayes: Bedingte Wahrscheinlichkeiten lassen sich mit der umgekehrten Kausalität umrechnen.", "Statistik Kap. 3")

add("mawi2",
    "Wann sind zwei Ereignisse unabhängig?",
    ["Wenn sie sich gegenseitig ausschließen", "Wenn P(A|B) = P(A) gilt", "Wenn P(A ∪ B) = 1", "Wenn A = B"],
    1, "Unabhängig: Eintritt von B beeinflusst Wahrscheinlichkeit von A nicht: P(A|B) = P(A).", "Statistik Kap. 3")

add("mawi2",
    "Was ist der Unterschied zwischen Ausschluss und Erfüllung eines Ereignisses?",
    ["Erfüllung: Ereignis tritt nicht ein", "Ausschluss: Ereignis tritt ein", "Ausschluss = komplementäres Ereignis tritt ein, Erfüllung = Ereignis tritt ein", "Kein Unterschied"],
    2, "Ausschluss: Komplementäre Frage gestellt (z.B. mind. 1x W6). Erfüllung: Ereignis tritt ein (z.B. 6x W6).", "Statistik Kap. 1")

add("mawi2",
    "Was ist eine Zufallsgröße?",
    ["Jede Messgröße", "Ein Prozess mit messbarem, aber vorher nicht vorhersehbarem Ausgang", "Nur diskrete Variablen", "Nur stetige Variablen"],
    1, "Zufallsgröße: Prozess mit messbarem Ausgang, aber vorher nicht vorhersehbar (z.B. Würfeln, Münzwurf).", "Statistik Kap. 2")

# Speichern
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(QS, f, ensure_ascii=False, indent=2)

print("✅ Neue Fragen hinzugefügt:")
for bank in QS:
    print(f"  {bank}: {len(QS[bank])} Fragen")
total = sum(len(v) for v in QS.values())
print(f"\nTOTAL: {total} Fragen")
