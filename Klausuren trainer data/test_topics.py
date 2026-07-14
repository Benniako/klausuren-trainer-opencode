"""Validiert, ob jede Frage einem Thema zugeordnet werden kann.

Die App nutzt bewusst first-match-wins: Wenn ein breiter Prefix und ein
spezifischer Prefix passen, gewinnt das erste Thema in topics.json.
"""
import json, os, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE, "_data", "questions_validated.json"), encoding="utf-8") as f:
    QS = json.load(f)
with open(os.path.join(BASE, "_data", "topics.json"), encoding="utf-8") as f:
    TOPICS = json.load(f)

# Bank-Mapping (Part -> Hauptfach-Bank)
PART_TO_BANK = {
    "bwl1": "bwl1", "bwl2": "bwl2",
    "mawi1": "mawi1", "mawi2": "mawi2",
    "vwl": "vwl", "wpr": "wpr", "perso": "perso",
}

total_matched = 0
total_questions = 0
total_orphans = 0
total_topics_without_questions = 0

for subj_key, topics in TOPICS.items():
    # Alle Fragen des Fachs sammeln
    subj_qs = []
    for bank in [subj_key]:
        subj_qs.extend([(bank, i, q) for i, q in enumerate(QS[bank])])

    total_questions += len(subj_qs)

    matched_count = 0
    orphans = []
    topic_counts = {topic["id"]: 0 for topic in topics}

    for bank, qi, q in subj_qs:
        matched_topic = None
        for topic in topics:
            for prefix in topic["filter"]:
                if q["src"].startswith(prefix):
                    matched_topic = topic["id"]
                    break
            if matched_topic:
                break
        if not matched_topic:
            orphans.append(q["src"][:80])
        else:
            topic_counts[matched_topic] += 1
            matched_count += 1

    empty_topics = [topic_id for topic_id, count in topic_counts.items() if count == 0]

    total_matched += matched_count
    total_orphans += len(orphans)
    total_topics_without_questions += len(empty_topics)

    status = "✅" if not orphans else "❌"
    print(f"{status} {subj_key}: {matched_count}/{len(subj_qs)} matched, {len(orphans)} orphans, {len(empty_topics)} empty topics")
    if orphans:
        print(f"   ORPHANS:")
        for o in set(orphans):
            print(f"     - {o}")
    if empty_topics:
        print(f"   EMPTY TOPICS:")
        for topic_id in empty_topics[:10]:
            print(f"     - {topic_id}")

print(f"\n{'='*50}")
print(f"TOTAL: {total_matched}/{total_questions} matched, {total_orphans} orphans, {total_topics_without_questions} empty topics")
print(f"Verdict: {'✅ ALL OK' if total_orphans == 0 else '❌ NEEDS FIX'}")
sys.exit(1 if total_orphans else 0)
