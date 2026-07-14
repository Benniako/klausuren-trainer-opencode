#!/usr/bin/env python3
"""Add WPR Probeklausur questions B and C to questions_validated.json"""
import json, sys, os

sys.stdout.reconfigure(encoding='utf-8')

DATA_PATH = os.path.join(os.path.dirname(__file__), '_data', 'questions_validated.json')

with open(DATA_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

new_questions = []

# ============================================================
# PROBEKLAUSUR B (21 questions)
# ============================================================

# B.1 - Richtig/Falsch → MC (Wann erfolgt die Abgabe einer empfangsbedürftigen WE unter Abwesenden?)
new_questions.append({
    "q": "Wann erfolgt die Abgabe einer empfangsbedürftigen Willenserklärung unter Abwesenden?",
    "o": [
        "Sobald der Erklärende die Erklärung so in Richtung auf den Empfänger auf den Weg gebracht hat, dass unter normalen Umständen mit dem Zugang zu rechnen ist.",
        "Sobald die Erklärung in den Machtbereich des Empfängers gelangt ist.",
        "Sobald der Erklärende seinen inneren Willen formuliert und handschriftlich fixiert hat.",
        "Erst dann, wenn der Erklärende den Brief tatsächlich eigenhändig in einen öffentlichen Postbriefkasten eingeworfen hat."
    ],
    "c": 0,
    "s": "Richtig: Abgabe und Zugang sind verschiedene Tatbestände. Die Abgabe erfolgt, wenn die Erklärung so in Richtung auf den Empfänger auf den Weg gebracht wurde, dass unter normalen Umständen mit dem Zugang zu rechnen ist (§ 130 Abs. 1 S. 1 BGB). Zugang = Machtbereich des Empfängers. Das Schreiben/Handschriftlich-Fixieren ist nur das interne Vorstadium.",
    "src": "WPR Probeklausur B.1, § 130 Abs. 1 S. 1 BGB"
})

# B.2 - Fill-in-the-blank (V, K, Gaming-PC)
new_questions.append({
    "t": "fitb",
    "q": "V möchte seinen gebrauchten Gaming-PC an K verkaufen. Er schreibt am 10.10. einen Brief mit Angebot über 850 €. V wirft diesen Brief am selben Tag um 23:00 Uhr in den Hausbriefkasten des K. K kommt um 23:30 Uhr nach Hause und liest das Angebot sofort durch. Am 11.10. bereut V sein Angebot und wirft um 07:00 Uhr ein Widerrufsschreiben ein. K liest den Widerruf erst um 13:00 Uhr. Am 12.10. ruft K bei V an und nimmt das Angebot an. Zu Recht?\n\nV hat dem K ein Angebot unterbreitet, das dem K rechtlich bereits am ____ .10. zugegangen ist.\nDer Inhalt des Telefonats des K ist nach dem ____ Empfängerhorizont als Annahmeerklärung auszulegen.\nV könnte sein Angebot nach § ____ Abs. 1 S. ____ BGB widerrufen haben. Dies ist allerdings nur möglich bis ____.",
    "c": "10; objektiven; 130; 2; zum Zugang des Angebots",
    "acceptable": ["10", "objektiven", "130", "2", "zum Zugang"],
    "s": "Zugang am 10.10. durch tatsächliche Kenntnisnahme (23:30 Uhr, obwohl spät). Objektiver Empfängerhorizont. Widerruf nach § 130 Abs. 1 S. 2 BGB nur bis zum Zugang möglich. Widerruf am 11.10. zu spät → Angebot war bereits bindend. Ergänzungsfrage: § 148 BGB erlaubt Fristsetzung; zulässig.",
    "src": "WPR Probeklausur B.2, §§ 130, 148 BGB"
})

# B.3 - Mixed MC (Kaufvertrag Bäcker)
new_questions.append({
    "q": "Sie stehen beim Bäcker und kaufen ein belegtes Brötchen für 3,50 €. Durch die mündliche Einigung ist ein Kaufvertrag zustande gekommen. Dieser begründet für den Käufer die Pflicht zur Zahlung des Kaufpreises und zur ____ der gekauften Sache nach § 433 Abs. ____ BGB. Voraussetzung für die Eigentumsübertragung nach § ____ S. 1 BGB ist:",
    "o": [
        "Abnahme / 2 / 929 / Einigung über Eigentumswechsel und Übergabe der Sache (Richtig)",
        "Abnahme / 2 / 929 / Dass das Geld passend bar bezahlt wird (Richtig)",
        "Lieferung / 1 / 929 / Ein wirksamer Kaufvertrag (Richtig)",
        "Abnahme / 2 / 929 / Ein wirksamer Kaufvertrag, Einigung und Übergabe, sowie Barzahlung (Richtig)"
    ],
    "c": 0,
    "s": "§ 433 Abs. 2 BGB: Käufer muss Kaufpreis zahlen UND Sache abnehmen. Eigentumsübertragung nach § 929 S. 1 BGB: Einigung + Übergabe. Kein Kausalprinzip → Kaufpreiszahlung ist KEINE Voraussetzung (Trennungs- und Abstraktionsprinzip!).",
    "src": "WPR Probeklausur B.3, §§ 433, 929 BGB"
})

# B.4 - Richtig/Falsch MC (invitatio ad offerendum)
new_questions.append({
    "q": "Welche der folgenden Aussagen bzgl. der 'invitatio ad offerendum' sind richtig?",
    "o": [
        "Es handelt sich um eine verbindliche Willenserklärung des Verkäufers.",
        "Das Ausstellen von Waren in einem Onlineshop ist rechtlich im Zweifel als invitatio ad offerendum zu qualifizieren.",
        "Sie dient dem Schutz des Verkäufers vor Schadensersatzansprüchen wegen Doppelverkauf bei knapper Ware.",
        "Eine invitatio ad offerendum kann durch ein einfaches 'Ja' des Kunden angenommen werden.",
        "Sie ist begrifflich nur im Rahmen von Werkverträgen anwendbar."
    ],
    "c": 1,
    "s": "Invitatio ad offerendum = Aufforderung zur Abgabe eines Angebots (KEIN verbindliches Angebot). Onlineshops mit 'In-den-Warenkorb'-Button = invitatio. Schutz bei Doppelverkauf = klassischer Zweck. 'Ja' des Kunden reicht nicht → Kunde gibt erst das Angebot ab. Nicht auf Werkverträge beschränkt.",
    "src": "WPR Probeklausur B.4, invitatio ad offerendum"
})

# B.5 - MC (Geheimer Vorbehalt § 116)
new_questions.append({
    "q": "Im Falle des geheimen Vorbehalts gem. § 116 Satz 1 BGB ('Guter Scherz')... (Nur eine Antwort!)",
    "o": [
        "ist die Willenserklärung stets von Anfang an nichtig.",
        "ist die Erklärung wirksam, wenn der Erklärende sich insgeheim vorbehält, das Erklärte nicht zu wollen, und der andere Teil den Vorbehalt nicht kennt.",
        "kann der Erklärende die Erklärung ohne Angabe von Gründen innerhalb von 14 Tagen widerrufen.",
        "greift der Grundsatz falsa demonstratio non nocet."
    ],
    "c": 1,
    "s": "§ 116 S. 1 BGB: Willenserklärung ist WIRKSAM, wenn Erklärender insgeheim vorbehält, das Erklärte nicht zu wollen, und Empfänger den Vorbehalt nicht kennt. Der Erklärende ist an seine Erklärung gebunden, auch wenn er sie nicht ernst meint.",
    "src": "WPR Probeklausur B.5, § 116 BGB"
})

# B.6 - MC (Schweigen als Annahme)
new_questions.append({
    "q": "Weinhändler V schickt K ein Schreiben: 'Biete Ihnen 6 Flaschen Bordeaux für 120 € an. Wenn ich innerhalb von einer Woche nichts von Ihnen höre, gehe ich von Ihrer Zustimmung aus.' K liest das Schreiben, antwortet nicht. Ist nach Ablauf der Woche ein Vertrag zustande gekommen?",
    "o": [
        "Ja, da das Schweigen im Rechtsverkehr immer als Zustimmung gilt.",
        "Ja, weil K das Angebot innerlich annehmen wollte und V das Schweigen so deklariert hat.",
        "Nein, da Schweigen im deutschen Zivilrecht grundsätzlich keine Willenserklärung darstellt und V dem K keine Antwortpflicht auferlegen kann."
    ],
    "c": 2,
    "s": "Schweigen ist grundsätzlich KEINE Willenserklärung im deutschen Zivilrecht. V kann dem K keine Antwortpflicht auferlegen. Auch wenn K innerlich zustimmen wollte, fehlt es an einer abgegebenen Annahmeerklärung.",
    "src": "WPR Probeklausur B.6, Willenserklärungen"
})

# B.7 - Richtig/Falsch MC (Erlöschen §§ 146 ff. BGB)
new_questions.append({
    "q": "Wann erlischt ein Angebot nach den §§ 146 ff. BGB?",
    "o": [
        "Verspätetes oder abänderndes Annahmeangebot gilt nach § 150 Abs. 2 BGB als Ablehnung verbunden mit neuem Antrag.",
        "Ein unter Anwesenden gemachtes Angebot erlischt, wenn es nicht sofort angenommen wird.",
        "Das Angebot erlischt automatisch, wenn der Empfänger vor der Annahme geschäftsunfähig wird.",
        "Das Angebot erlischt, wenn der Antragende seine Meinung 24 Stunden nach Zugang per E-Mail widerruft."
    ],
    "c": 0,
    "s": "§ 150 Abs. 2: Verspätete/abändernde Annahme = Ablehnung + neuer Antrag (RICHTIG). § 147 Abs. 1: Angebot unter Anwesenden erlischt bei Nicht-Annahme sofort (RICHTIG). § 153: Geschäftsunfähigkeit des Empfängers lässt Angebot im Zweifel fortbestehen (FALSCH). Widerruf nach Zugang: Angebot ist bindend, § 145 BGB (FALSCH).",
    "src": "WPR Probeklausur B.7, §§ 146-153 BGB"
})

# B.8 - MC (Rechts- und Geschäftsfähigkeit Renter R)
new_questions.append({
    "q": "Der demente und im Vollrausch (3,5 Promille) befindliche Rentner R (88 Jahre) unterschreibt einen Vertrag. Juristisch ist er im Moment der Unterschrift...",
    "o": [
        "rechtsfähig, aber geschäftsunfähig.",
        "weder rechtsfähig noch geschäftsfähig.",
        "beschränkt geschäftsfähig.",
        "sowohl rechts- wie geschäftsfähig."
    ],
    "c": 0,
    "s": "Rechtsfähig ist jeder Mensch ab Geburt (§ 1 BGB) → R ist rechtsfähig. Geschäftsunfähig nach § 104 Nr. 2 BGB: Wer sich in einem die freie Willensbestimmung ausschließenden Zustand krankhafter Störung der Geistestätigkeit ODER im Vollrausch befindet. 3,5 Promille + Demenz → geschäftsunfähig.",
    "src": "WPR Probeklausur B.8, §§ 1, 104 BGB"
})

# B.9 - Fill-in-the-blank (Gutachtenstil: Minderjähriger M, Moped)
new_questions.append({
    "t": "fitb",
    "q": "Der erkennbar 16-jährige M kauft im Autohaus des V ein Moped für 1.800 €. Er behauptet wahrheitswidrig, das Geld stamme aus einer Erbschaft. V hat das Moped auf Lager. Zwei Tage später ruft V die Eltern (E) an und erklärt, er fühle sich nicht gebunden. Die E erklären: 'Wir stimmen dem Kauf hiermit ausdrücklich zu!' Wie ist die Rechtslage?\n\nZwischen V und ____ könnte ein Kaufvertrag bestehen. Dieser ist in Ansehung des Alters des M ____ unwirksam. M ist noch nicht volljährig gemäß § ____ BGB, aber auch nicht geschäftsunfähig i.S.v. § 104 Nr. 1 BGB. Seine Willenserklärung wäre nach § ____ zunächst nur wirksam, wenn seine Eltern zuvor zugestimmt hätten oder das Rechtsgeschäft für ihn ____ vorteilhaft gewesen wäre. Letzteres ist bei einem Kaufvertrag für den Käufer ____.\nDanach hängt die Wirksamkeit des Kaufvertrages an der nachträglichen Zustimmung ('____') der E. Diese erfolgte zwar im Telefonat mit V; sie war aber rechtlich wirkungslos, weil zuvor V den Vertrag nach § ____ Abs. 1 BGB ____ hatte.",
    "c": "M; schwebend; 2; 107; lediglich rechtlich; nachteilhaft; Genehmigung; 108; widerrufen",
    "acceptable": ["M", "schwebend", "2", "107", "lediglich rechtlich", "nachteilhaft", "Genehmigung", "108", "widerrufen"],
    "s": "M = Volljährigkeit = 18 (§ 2 BGB). Schwebend unwirksam = Zustimmung noch möglich. § 107 BGB: Einwilligung der Eltern nötig, sofern nicht lediglich rechtlich vorteilhaft. Kaufvertrag = nachteilhaft für Käufer (Zahlungspflicht). Nachträgliche Zustimmung = Genehmigung (§ 108 BGB). Widerruf nach § 108 Abs. 1 BGB möglich. Minderjährigkeit erkennbar, aber wahrheitswidrige Angabe → unerheblich.",
    "src": "WPR Probeklausur B.9, §§ 2, 104, 107, 108 BGB"
})

# B.10 - MC (AGB Klauselverbot)
new_questions.append({
    "q": "Verstößt eine Klausel in AGB gegen ein gesetzliches Klauselverbot ohne Wertungsmöglichkeit, so ist diese Klausel... (Nur eine Antwort!)",
    "o": [
        "wirksam, sofern der Kunde Kaufmann ist.",
        "unwirksam nach § 309 BGB.",
        "anfechtbar wegen arglistiger Täuschung.",
        "automatisch Gegenstand einer richterlichen Vertragsanpassung."
    ],
    "c": 1,
    "s": "§ 309 BGB enthält Klauselverbote ohne Wertungsmöglichkeit ('Black List'). Verstößt eine AGB-Klausel dagegen, ist sie unwirksam (§ 309 S. 1 BGB). Der Vertrag bleibt im Übrigen wirksam (§ 306 Abs. 2 BGB), anstelle der unwirksamen Klauseln treten die gesetzlichen Vorschriften.",
    "src": "WPR Probeklausur B.10, § 309 BGB"
})

# B.11 - Mixed Richtig/Falsch + Fill-in (Stellvertretung)
new_questions.append({
    "t": "fitb",
    "q": "Welche Aussagen zur aktiven Stellvertretung sind richtig/falsch? Wo ist sie geregelt?\n\nBei ihr gibt der Vertreter eine eigene Willenserklärung im Namen des Vertretenen ab. (Richtig/Falsch?)\nBei ihr nimmt der Vertreter bloß eine Erklärung für den Vertretenen entgegen. (Richtig/Falsch?)\nEin Botenbericht unterscheidet sich dadurch, dass der Bote keinen eigenen Entscheidungsspielraum hat. (Richtig/Falsch?)\nSie führt dazu, dass die Rechtsfolgen unmittelbar in der Person des Vertreters eintreten. (Richtig/Falsch?)\nGeregelt ist die Stellvertretung im Kern in § ____ Abs. ____ BGB.",
    "c": "Richtig; Falsch; Richtig; Falsch; 164; 1",
    "acceptable": ["Richtig", "Falsch", "164", "1"],
    "s": "Aktive Stellvertretung: Vertreter gibt EIGENE WE im Namen des Vertretenen ab (RICHTIG). Erklärung entgegennehmen = passive Stellvertretung (FALSCH). Bote: kein Entscheidungsspielraum → Unterschied zur Stellvertretung (RICHTIG). Rechtsfolgen treffen den VERTRETENEN, nicht den Vertreter (FALSCH). § 164 Abs. 1 BGB.",
    "src": "WPR Probeklausur B.11, § 164 BGB"
})

# B.12 - Richtig/Falsch MC (Offenkundigkeit Stellvertretung)
new_questions.append({
    "q": "Welche Aussagen bezüglich der Offenkundigkeit bei der Stellvertretung sind richtig?",
    "o": [
        "Das Handeln im Namen des Vertretenen muss stets ausdrücklich im Vertragstext formuliert sein.",
        "Tritt der Wille, in fremdem Namen zu handeln, nicht erkennbar hervor, kommt das Geschäft im Zweifel mit dem Vertreter selbst zustande (§ 164 Abs. 2 BGB).",
        "Beim 'Geschäft für den, den es angeht' (Bargeschäfte des täglichen Lebens) ist das Offenkundigkeitsprinzip durchbrochen.",
        "Eine Vertretung ohne Offenkundigkeit führt zwingend zur Nichtigkeit des gesamten Vertrags."
    ],
    "c": 1,
    "s": "§ 164 Abs. 1 S. 2 BGB: Handeln im Namen kann sich auch aus den Umständen ergeben → nicht stets ausdrücklich (FALSCH). § 164 Abs. 2: Kein Offenkundigkeitswillen → Geschäft mit Vertreter (RICHTIG). Bargeschäfte = Offenkundigkeit entbehrlich (RICHTIG). Ohne Offenkundigkeit → Eigengeschäft, nicht Nichtigkeit (FALSCH).",
    "src": "WPR Probeklausur B.12, § 164 BGB"
})

# B.13 - Richtig/Falsch (Voraussetzungen Stellvertretung)
new_questions.append({
    "q": "Welche Voraussetzungen müssen ZWINGEND kumulativ vorliegen für eine wirksame Stellvertretung?",
    "o": [
        "Zulässigkeit der Stellvertretung (kein höchstpersönliches Geschäft)",
        "Abgabe einer eigenen Willenserklärung durch den Vertreter",
        "Handeln im Namen des Vertretenen (Offenkundigkeit)",
        "Bestehen einer Vertretungsmacht (Vollmacht oder gesetzliche Vertretung)",
        "Die vorherige notarielle Beglaubigung der Vollmachtsurkunde"
    ],
    "c": 0,
    "s": "Vier zwingende Voraussetzungen: (1) Zulässigkeit, (2) eigene WE des Vertreters, (3) Handeln im Namen (Offenkundigkeit), (4) Vertretungsmacht. NOTARIELLE Beglaubigung ist NICHT zwingend → § 167 Abs. 2 BGB: Vollmacht bedarf nicht der Form des Hauptgeschäfts.",
    "src": "WPR Probeklausur B.13, § 164 Abs. 1 BGB"
})

# B.14 - Sort (Prüfungsschema Vollmacht)
new_questions.append({
    "t": "sort",
    "q": "Ordnen Sie das Prüfungsschema für die zivilrechtliche Prüfung einer Vollmacht (Rechtsgeschäftliche Vertretungsmacht) richtig an (1–4):",
    "o": [
        "Erlöschen der Vollmacht (z.B. § 168 BGB)",
        "Erteilung der Vollmacht (§ 167 BGB)",
        "Kein Überschreiten der Grenzen der Vollmacht (Umfang)",
        "Bestehen einer wirksamen Vollmacht im Zeitpunkt des Vertragsschlusses"
    ],
    "correctOrder": [1, 3, 0, 2],
    "s": "Prüfungsreihenfolge: (1) Erteilung der Vollmacht (§ 167 BGB) → (2) Bestehen im Zeitpunkt des Vertragsschlusses → (3) Erlöschen (§ 168 BGB) → (4) Grenzen/Umfang. Logisch: Erst Erteilung, dann Bestehen, dann Erlöschen, dann Umfang.",
    "src": "WPR Probeklausur B.14, §§ 167, 168 BGB"
})

# B.15 - MC (Irrtum: Versprechen Hummer)
new_questions.append({
    "q": "Käufer K möchte das Gericht Nr. 24 (Schnitzel, 15 €) bestellen. Er verspricht sich und sagt: 'Nummer 42' (Hummer, 65 €). Was für ein Irrtum liegt vor?",
    "o": [
        "Erklärungsirrtum",
        "Eigenschaftsirrtum",
        "Motivirrtum",
        "Inhaltsirrtum"
    ],
    "c": 3,
    "s": "Inhaltsirrtum (§ 119 Abs. 1 Alt. 1 BGB): K weiß genau was er sagt ('Nummer 42'), irrt sich aber über die BEDEUTUNG dieses Begriffs. Er dachte, 'Nr. 42' bedeute Schnitzel. Kein Erklärungsirrtum (Versprechen/Vertippen), sondern inhaltliches Missverständnis.",
    "src": "WPR Probeklausur B.15, § 119 BGB"
})

# B.16 - Fill-in-the-blank (Anfechtung)
new_questions.append({
    "t": "fitb",
    "q": "Füllen Sie die Lücken zum Thema Anfechtung korrekt aus!\n\nWird eine Willenserklärung erfolgreich angefochten, so ist sie als von ____ an als nichtig anzusehen (ex-tunc-Wirkung) gemäß § ____ Abs. 1 BGB. Wer den Schaden ersetzen muss, den der andere Teil dadurch erleidet, dass er auf die Gültigkeit der Erklärung vertraut hat (sog. ____ Interesse), ist in § ____ BGB geregelt. Dieser Schadensersatz ist begrenzt durch das sogenannte ____ Interesse. Die Anfechtung wegen arglistiger Täuschung oder widerrechtlicher Drohung (§ 123 BGB) muss innerhalb der Frist des § ____ Abs. 1 BGB erfolgen. Diese beträgt ____ Jahr und beginnt mit dem Zeitpunkt, in welchem der Anfechtungsberechtigte die Täuschung ____ bzw. die Zwangslage aufhört. Sie ist spätestens nach ____ Jahren ab Abgabe der Willenserklärung ausgeschlossen.",
    "c": "Anfang an; 142; negatives; 122; positives; 124; ein; entdeckt; 10",
    "acceptable": ["Anfang an", "142", "negatives", "122", "positives", "124", "ein", "entdeckt", "10"],
    "s": "§ 142 Abs. 1 BGB: Ex-tunc-Wirkung (von Anfang an nichtig). § 122 BGB: Negatives Interesse (Vertrauensschaden). Positives Interesse = Erfüllungsinteresse (Obergrenze). § 124 Abs. 1: 1 Jahr Frist bei Täuschung/Drohung. Entdeckt bzw. Aufhören der Zwangslage. § 124 Abs. 2: Spätestens 10 Jahre.",
    "src": "WPR Probeklausur B.16, §§ 122, 124, 142 BGB"
})

# B.17 - MC (Kündigung WhatsApp)
new_questions.append({
    "q": "Mieter M kündigt seinen Mietvertrag per WhatsApp: 'Hiermit kündige ich die Wohnung zum nächsten Termin.' Reicht dies aus?",
    "o": [
        "Ja, WhatsApp erfüllt die Textform.",
        "Nein, nach § 568 Abs. 1 BGB bedarf die Kündigung von Wohnraummietverhältnissen zwingend der strengen Schriftform (§ 126 BGB), d.h. einer eigenhändigen Namensunterschrift auf Papier.",
        "Ja, da Verträge im BGB im Sinne der Digitalisierung formfrei gekündigt werden können."
    ],
    "c": 1,
    "s": "§ 568 Abs. 1 BGB: Kündigung von Wohnraummietverhältnissen erfordert SCHRIFFORM (§ 126 BGB) = eigenhändige handschriftliche Unterschrift auf Papier. WhatsApp = nur Textform (§ 126b BGB) → NICHT ausreichend. Kündigung ist formnichtig (§ 125 S. 1 BGB).",
    "src": "WPR Probeklausur B.17, §§ 126, 568 BGB"
})

# B.18 - MC (Erklärungsirrtum Sneaker)
new_questions.append({
    "q": "V verkauft online limitierte Sneaker. K klickt versehentlich doppelt auf 'Bestellen' und kauft 2 Paar à 250 €. Er fechtet wegen Erklärungsirrtums an. Wann ist der Irrtum subjektiv und objektiv erheblich?",
    "o": [
        "K wollte tatsächlich nur ein Paar haben (subjektiv), und ein verständiger Dritter hätte nicht grundlos zwei identische Paare in derselben Größe in einer Sekunde bestellt (objektiv).",
        "K stellt fest, dass die Sneaker optisch nicht gefallen, weil die Farbe im Tageslicht anders wirkt.",
        "K fechtet ab, weil sein Erzfeind dieselben Schuhe trägt."
    ],
    "c": 0,
    "s": "§ 119 Abs. 1 BGB verlangt subjektive UND objektive Erheblichkeit. Subjektiv: K wollte nur ein Paar. Objektiv: Kein verständiger Dritter hätte zwei identische Paare bestellt. Die anderen Optionen sind Motivirrtümer → unbeachtlich.",
    "src": "WPR Probeklausur B.18, § 119 Abs. 1 BGB"
})

# B.19 - Fill-in-the-blank Gutachtenstil (Minderjähriger S, Sammelfigur)
new_questions.append({
    "t": "fitb",
    "q": "Der 12-jährige S kauft im Comicladen eine Sammelfigur für 45 € (empfohlen ab 14 Jahren). Er darf sie sofort mitnehmen, soll aber in 2 Wochen zahlen. Er bekommt monatlich 20 € Taschengeld. Die Eltern verbieten den Kauf. H schickt nach 3 Wochen einen Brief an die Eltern, die nicht antworten.\n\nH ________ gegen S einen ________ auf Zahlung von 45 € aus § ________ Abs. ________ BGB haben.\nA. Anspruch entstanden: Zwischen H und S müsste ein wirksamer ________ zustande gekommen sein. Dieser kommt durch zwei übereinstimmende Willenserklärungen, namentlich Angebot und ________, zustande.\n1. S ist mit 12 Jahren nach § 104 Nr. 1 BGB nicht geschäftsunfähig, aber nach § ________ BGB in der Geschäftsfähigkeit ________.\n2. Nach § 107 BGB bedarf der Minderjährige zu einer Willenserklärung, durch die er nicht lediglich einen ________ Vorteil erlangt, der Einwilligung seiner gesetzlichen Vertreter. Ein Kaufvertrag ist für S mithin rechtlich ________.\n3. Die Vereinbarung ist auch nicht nach § ________ BGB (Taschengeldparagraph) wirksam, da S den Kaufpreis nicht mit den ihm überlassenen Mitteln ________ hat.\n4. Der Vertrag ist somit zunächst ________ unwirksam. H fordert die Eltern gem. § ________ Abs. 1 BGB zur Erklärung auf. Innerhalb von ________ Wochen keine Antwort → Genehmigung als ________.\nB. Ergebnis: H ________ gegen S keinen Anspruch auf ________ von 45 €.",
    "c": "könnte; Anspruch; 433; 2; Kaufvertrag; Annahme; 106; beschränkt; rechtlich vorteilhaften; nachteilhaft; 110; bewirkt; schwebend; 108; zwei; verweigert; hat; Zahlung",
    "acceptable": ["könnte", "Anspruch", "433", "2", "Kaufvertrag", "Annahme", "106", "beschränkt", "rechtlich vorteilhaften", "nachteilhaft", "110", "bewirkt", "schwebend", "108", "zwei", "verweigert", "hat", "Zahlung"],
    "s": "H könnte Anspruch auf Zahlung aus § 433 Abs. 2 BGB haben. Kaufvertrag durch Angebot + Annahme. § 106 BGB: beschränkte Geschäftsfähigkeit. § 107: Einwilligung nötig, sofern nicht lediglich rechtlich vorteilhaft. Kaufvertrag = nachteilhaft. § 110: Taschengeldparagraph → nicht anwendbar bei Stundung. Schwebend unwirksam. § 108 Abs. 1: Genehmigung/Verweigerung. 2 Wochen Frist → Verweigert. Ergebnis: Kein Anspruch auf Zahlung.",
    "src": "WPR Probeklausur B.19, §§ 106, 107, 108, 110, 433 BGB"
})

# B.20 - MC (Verjährung § 214 Abs. 1)
new_questions.append({
    "q": "Welche Wirkung hat der Eintritt der Verjährung eines Anspruchs nach § 214 Abs. 1 BGB?",
    "o": [
        "Der Anspruch erlischt vollständig und existiert rechtlich nicht mehr.",
        "Der Schuldner ist berechtigt, die Leistung dauerhaft zu verweigern (Leistungsverweigerungsrecht/Einrede).",
        "Das Gericht muss die Verjährung in einem Prozess von Amts wegen immer automatisch berücksichtigen.",
        "Der Gläubiger macht sich strafbar, wenn er den verjährten Betrag trotzdem fordert."
    ],
    "c": 1,
    "s": "§ 214 Abs. 1 BGB: Verjährung begründet ein Leistungsverweigerungsrecht (Einrede). Der Anspruch ERLEGT NICHT → er besteht weiter, ist aber nicht mehr durchsetzbar. Keine Amtsberücksichtigung → Einrede只有 auf Einwendung des Schuldners. Keine Strafbarkeit.",
    "src": "WPR Probeklausur B.20, § 214 BGB"
})

# B.21 - Richtig/Falsch MC (Verjährungsfristen)
new_questions.append({
    "q": "Welche Aussagen bezüglich der Verjährungsfristen sind richtig/falsch?",
    "o": [
        "Die regelmäßige Verjährungsfrist beträgt drei Jahre (§ 195 BGB).",
        "Schadensersatzansprüche bei Verletzung von Leben, Körper oder Gesundheit verjähren in 30 Jahren (§ 199 Abs. 2 BGB).",
        "Die regelmäßige Verjährungsfrist beginnt immer genau an dem Tag, an dem der Anspruch entstanden ist.",
        "Greift der Gläubiger zu gerichtlichen Maßnahmen (z.B. Klage), führt dies nach § 204 BGB zur Hemmung der Verjährung."
    ],
    "c": 0,
    "s": "§ 195: Regelmäßige Verjährung = 3 Jahre (RICHTIG). § 199 Abs. 2: 30 Jahre bei Lebensverletzung o.ä. (RICHTIG). Beginn: Schluss des Jahres der Entstehung/Kenntnis (§ 199 Abs. 1) → NICHT am Tag genau (FALSCH). Klage = Hemmung nach § 204 BGB (RICHTIG).",
    "src": "WPR Probeklausur B.21, §§ 195, 199, 204 BGB"
})

# ============================================================
# PROBEKLAUSUR C (21 questions)
# ============================================================

# C.1 - Richtig/Falsch MC (Zugang Abwesende)
new_questions.append({
    "q": "Unter welchen Voraussetzungen ist eine empfangsbedürftige WE unter Abwesenden zugegangen (§ 130 Abs. 1 S. 1 BGB)?",
    "o": [
        "Sobald sie so in den Machtbereich des Empfängers gelangt ist, dass dieser unter normalen Umständen Kenntnis nehmen kann.",
        "Der Zugang wird ausgeschlossen, dass der Empfänger im Urlaub oder Krankenhaus ist.",
        "Sobald sie vom Erklärenden zur Post gegeben wurde.",
        "Erlangt der Empfänger tatsächlich vor den üblichen Leerungszeiten Kenntnis, gilt die Erklärung bereits in diesem Moment als zugegangen."
    ],
    "c": 0,
    "s": "Standarddefinition: Zugang = Machtbereich + Möglichkeit zur Kenntnisnahme unter normalen Umständen (RICHTIG). Urlaub/Krankenhaus hindert NICHT → Erklärung gelangt dennoch in Machtbereich (FALSCH). Einwurf/Postgeben = Abgabe, nicht Zugang (FALSCH). Tatsächliche Kenntnisnahme = sofortiger Zugang (RICHTIG).",
    "src": "WPR Probeklausur C.1, § 130 Abs. 1 S. 1 BGB"
})

# C.2 - Fill-in-the-blank (V, K, Kaffeemaschine)
new_questions.append({
    "t": "fitb",
    "q": "V möchte seine gebrauchte Siebträger-Kaffeemaschine verkaufen. Er schreibt K am 15.05. eine E-Mail mit Angebot über 400 €. Die E-Mail geht um 18:00 Uhr ein. K liest am Abend um 22:00 Uhr. Am 16.05. um 07:30 Uhr wirft V einen handschriftlichen Widerruf-Zettel ein. K liest diesen um 17:00 Uhr. Am 17.05. ruft K bei V an und nimmt an. Zu Recht?\n\nV hat dem K ein Angebot unterbreitet, das dem K rechtlich bereits am ____ .05. zugegangen ist.\nDer Inhalt des Telefonats ist nach dem ____ Empfängerhorizont als Annahmeerklärung auszulegen.\nV könnte sein Angebot nach § ____ Abs. 1 S. ____ BGB widerrufen haben. Dies ist allerdings nur möglich bis ____.\n\nErgänzungsfrage: Wenn V geschrieben hätte: 'Dieses Angebot ist freibleibend', handelt es sich dann um ein bindendes Angebot?\nAntwort: Nein, durch solche Zusätze schließt der Erklärende die Bindungswirkung seines Antrags nach § ____ BGB aus. Es liegt dann rechtlich nur eine ____ vor.",
    "c": "15; objektiven; 130; 2; zum Zugang des Angebots; 145; invitatio ad offerendum",
    "acceptable": ["15", "objektiven", "130", "2", "zum Zugang", "145", "invitatio ad offerendum"],
    "s": "Zugang am 15.05. durch E-Mail-Eingang im Postfach zu geschäftsüblichen Zeiten (18:00 Uhr). Objektiver Empfängerhorizont. § 130 Abs. 1 S. 2 BGB: Widerruf nur bis Zugang. Widerruf am 16.05. zu spät → Angebot war am 15.05. bereits bindend. Ergänzungsfrage: 'Freibleibend' = invitatio ad offerendum, § 145 BGB.",
    "src": "WPR Probeklausur C.2, §§ 130, 145 BGB"
})

# C.3 - Mixed MC (Kaufvertrag Supermarkt)
new_questions.append({
    "q": "Sie kaufen im Supermarkt eine Flasche Limonade für 2,00 €. Kaufvertrag zustande gekommen. Dieser verpflichtet den Verkäufer nach § 433 Abs. 1 BGB zur ____ der Sache und zur ____ des Eigentums. Voraussetzung für die Eigentumsübertragung nach § ____ S. 1 BGB ist/sind:",
    "o": [
        "Übergabe / Verschaffung / 929 / Einigung über Eigentumsübergang und Übergabe der Sache (Richtig)",
        "Übergabe / Verschaffung / 929 / Dass der Kaufpreis tatsächlich bezahlt wurde (Richtig)",
        "Abnahme / Zahlung / 929 / Ein wirksamer Kaufvertrag (Richtig)",
        "Übergabe / Verschaffung / 929 / Einigung, Übergabe und Bezahlung (Richtig)"
    ],
    "c": 0,
    "s": "§ 433 Abs. 1 BGB: Verkäufer muss Sache ÜBERGEBEN und Eigentum VERSCHAFFEN. Eigentumsübertragung nach § 929 S. 1: Einigung + Übergabe. KEIN Kausalprinzip → Bezahlung ist KEINE Voraussetzung (Trennungs-/Abstraktionsprinzip!).",
    "src": "WPR Probeklausur C.3, §§ 433, 929 BGB"
})

# C.4 - Richtig/Falsch MC (invitatio ad offerendum)
new_questions.append({
    "q": "Welche Aussagen zur 'invitatio ad offerendum' sind richtig?",
    "o": [
        "Eine Speisekarte im Restaurant ist im Zweifel als verbindliches Angebot des Wirts zu verstehen.",
        "Sie stellt eine Aufforderung an andere dar, ihrerseits ein Angebot abzugeben.",
        "Der Zweck liegt unter anderem darin, dass der Verkäufer prüfen kann, ob sein Vertragspartner kreditwürdig ist.",
        "Wenn ein Kunde im Supermarkt eine Ware auf das Kassenband legt, gibt erst er damit das rechtlich bindende Angebot ab."
    ],
    "c": 1,
    "s": "Speisekarte = invitatio, NICHT verbindliches Angebot (FALSCH). Invitatio = Aufforderung zur Abgabe eines Angebots (RICHTIG). Kreditwürdigkeitsprüfung = klassischer Zweck (RICHTIG). Auflegen auf Band = Angebot des Kunden (RICHTIG).",
    "src": "WPR Probeklausur C.4, invitatio ad offerendum"
})

# C.5 - MC (Falsa demonstratio non nocet)
new_questions.append({
    "q": "Was versteht man unter dem zivilrechtlichen Grundsatz 'falsa demonstratio non nocet'? (Nur eine Antwort!)",
    "o": [
        "Ein Vertrag ist nichtig, wenn die Parteien sich über den Inhalt geirrt haben.",
        "Haben die Parteien übereinstimmend dasselbe gewollt, den Gegenstand im Vertragstext aber versehentlich falsch bezeichnet, gilt das tatsächlich Gewollte.",
        "Wer eine falsche Erklärung abgibt, muss dem anderen Teil den Vertrauensschaden ersetzen.",
        "Ein geheimer Vorbehalt schadet der Wirksamkeit einer Willenserklärung nicht."
    ],
    "c": 1,
    "s": "Falsa demonstratio non nocet = falsche Bezeichnung schadet nicht. Haben beide Parteien dasselbe gewollt, gilt das Tatsächlich Gewollte, auch wenn der Vertragstext falsch bezeichnet ist. Keine Nichtigkeit bei Irrtum (1. option = § 119). 3. option = § 122 (negatives Interesse). 4. option = § 116 (geheimer Vorbehalt).",
    "src": "WPR Probeklausur C.5, falsa demonstratio non nocet"
})

# C.6 - MC (Annahme nicht abgeschickt)
new_questions.append({
    "q": "A schreibt B per SMS: 'Verkaufe dir meine PS5 für 250 €.' B liest die Nachricht, will annehmen, tippt 'Ja, super, nehme ich!', vergisst aber abgelenkt auf 'Senden' zu klicken. Ist ein Vertrag zustande gekommen?",
    "o": [
        "Ja, da der Wille des B zur Annahme eindeutig feststeht.",
        "Nein, da die Annahmeerklärung als empfangsbedürftige Willenserklärung nicht abgegeben und dem A somit nicht zugegangen ist.",
        "Ja, weil A mit einer Annahme des B unter normalen Umständen fest rechnen durfte."
    ],
    "c": 1,
    "s": "Annahme = empfangsbedürftige Willenserklärung. Ohne Absenden fehlt das Element der ABGABE. Der Wille allein genügt nicht → Abgabe + Zugang sind erforderlich. A durfte nicht mit einer bestimmten Annahme rechnen.",
    "src": "WPR Probeklausur C.6, Annahme, §§ 147, 130 BGB"
})

# C.7 - Richtig/Falsch MC (Erlöschen Angebot)
new_questions.append({
    "q": "Unter welchen Umständen erlischt ein Angebot gem. den §§ 146 ff. BGB?",
    "o": [
        "Ein Angebot erlischt, wenn der Empfänger es gegenüber dem Antragenden ablehnt.",
        "Wurde dem Empfänger eine Frist zur Annahme gesetzt, erlischt das Angebot erst, wenn der Antragende es nach Ablauf der Frist aktiv widerruft.",
        "Stirbt der Antragende nach der Abgabe, aber vor der Annahme, erlischt das Angebot im Zweifel nicht (§ 153 BGB).",
        "Eine verspätete Annahme gilt als Ablehnung verbunden mit neuem Antrag (§ 150 Abs. 1 BGB)."
    ],
    "c": 0,
    "s": "§ 146 Alt. 1: Angebot erlischt bei Ablehnung (RICHTIG). § 146 Alt. 2: Fristablauf = automatisches Erlöschen, kein aktiver Widerruf nötig (FALSCH). § 153: Tod des Antragenden → Angebot erlischt im Zweifel nicht (RICHTIG). § 150 Abs. 1: Verspätete Annahme = Ablehnung + neuer Antrag (RICHTIG).",
    "src": "WPR Probeklausur C.7, §§ 146-153 BGB"
})

# C.8 - MC (6-jähriger Felix)
new_questions.append({
    "q": "Der 6-jährige Felix kauft sich am Kiosk eine Tüte Süßigkeiten für 1,50 € von seinem Taschengeld. Rechtlich ist Felix...",
    "o": [
        "beschränkt geschäftsfähig, der Kauf ist über den Taschengeldparagraphen (§ 110 BGB) wirksam.",
        "geschäftsunfähig, seine Willenserklärung ist gem. § 105 Abs. 1 BGB nichtig.",
        "beschränkt geschäftsfähig, der Vertrag ist schwebend unwirksam.",
        "rechtsunfähig, da er noch nicht das 7. Lebensjahr vollendet hat."
    ],
    "c": 1,
    "s": "§ 104 Nr. 1 BGB: Geschäftsunfähig sind Kinder VOR Vollendung des 7. Lebensjahres. Felix = 6 Jahre → geschäftsunfähig. § 105 Abs. 1: Geschäftsunfähige → Willenserklärung NICHTIG. Taschengeldparagraph (§ 110 BGB) greift erst ab beschränkter Geschäftsfähigkeit (ab 7 Jahren).",
    "src": "WPR Probeklausur C.8, §§ 104, 105 BGB"
})

# C.9 - Fill-in-the-blank (Gutachtenstil: Minderjähriger M, Tablet)
new_questions.append({
    "t": "fitb",
    "q": "Der 15-jährige M kauft im Elektromarkt des V ein gebrauchtes Tablet für 150 € ohne Wissen der Eltern. M behauptet wahrheitswidrig, seine Eltern hätten erlaubt. V übergibt M das Gerät, aber Zahlung erst in einer Woche. Zwei Tage später erfährt V, dass M erst 15 ist. V ruft die Eltern (E) an und erklärt: 'Ich trete vom Vertrag zurück.' Die E entgegnen: 'Wir genehmigen den Kauf hiermit!'\n\nZwischen V und ________ könnte ein Kaufvertrag bestehen. Dieser ist in Ansehung des Alters des M ________ unwirksam. M ist beschränkt geschäftsfähig gemäß § ________ BGB. Seine Willenserklärung ist nach § 107 BGB ohne Einwilligung der Eltern nur wirksam, wenn das Geschäft für ihn ________ vorteilhaft ist. Ein Kaufvertrag ist für M jedoch rechtlich ________.\nEine Wirksamkeit über den Taschengeldparagraphen (§ 110 BGB) scheidet aus, da M den Kaufpreis bei Vertragsschluss nicht mit eigenen Mitteln ________ hat.\nDie nachträgliche Genehmigung der E erfolgte im Telefonat. Sie ist jedoch unwirksam, da V zuvor gem. § ________ Abs. 1 BGB den ________ erklärt hat.",
    "c": "M; schwebend; 106; rechtlich vorteilhaften; nachteilhaft; bewirkt; 108; Widerruf",
    "acceptable": ["M", "schwebend", "106", "rechtlich vorteilhaften", "nachteilhaft", "bewirkt", "108", "Widerruf"],
    "s": "M = Minderjähriger Vertragspartner. Schwebend unwirksam. § 106 BGB: beschränkte Geschäftsfähigkeit. § 107: Einwilligung nötig, sofern nicht lediglich rechtlich vorteilhaft. Kaufvertrag = nachteilhaft. § 110: Taschengeldparagraph → nicht bei Stundung. § 108 Abs. 1: Widerruf der Genehmigung möglich, wenn vorherige Erklärung erfolgt.",
    "src": "WPR Probeklausur C.9, §§ 106, 107, 108, 110 BGB"
})

# C.10 - MC (AGB unwirksame Klausel)
new_questions.append({
    "q": "Wenn einzelne Klauseln in AGB unwirksam sind, wie wirkt sich das auf den restlichen Vertrag aus? (Nur eine Antwort!)",
    "o": [
        "Der gesamte Vertrag ist nach § 306 Abs. 1 BGB im Zweifel unwirksam.",
        "Der Vertrag bleibt im Übrigen wirksam, anstelle der unwirksamen Klauseln treten die gesetzlichen Vorschriften (§ 306 Abs. 2 BGB).",
        "Der Vertrag muss von einem Notar neu aufgesetzt werden.",
        "Der Verwender der AGB kann den Vertrag wegen Irrtums anfechten."
    ],
    "c": 1,
    "s": "§ 306 Abs. 2 BGB: Salvatorische Klausel des Gesetzes. Vertrag bleibt im Übrigen wirksam. Anstelle der unwirksamen Klauseln treten die gesetzlichen Vorschriften. Keine Gesamtnichtigkeit, kein Notarzwang.",
    "src": "WPR Probeklausur C.10, § 306 Abs. 2 BGB"
})

# C.11 - Richtig/Falsch + Fill-in (Stellvertretung)
new_questions.append({
    "t": "fitb",
    "q": "Welche Aussagen zur Stellvertretung sind richtig/falsch?\n\nBei der aktiven Stellvertretung gibt der Vertreter eine eigene WE im Namen des Vertretenen ab. (Richtig/Falsch?)\nBei der passiven Stellvertretung nimmt der Vertreter eine WE für den Vertretenen entgegen. (Richtig/Falsch?)\nEin Bote gibt eine eigene WE ab, hat aber keinen Entscheidungsspielraum. (Richtig/Falsch?)\nDie passive Stellvertretung ist in § ________ Abs. ________ S. ________ BGB geregelt.",
    "c": "Richtig; Richtig; Falsch; 164; 3; 1",
    "acceptable": ["Richtig", "Falsch", "164", "3", "1"],
    "s": "Aktive Stellvertretung: eigene WE im Namen des Vertretenen (RICHTIG, § 164 Abs. 1 S. 1). Passive: Entgegennehmen einer WE für den Vertretenen (RICHTIG, § 164 Abs. 3 S. 1). Bote: gibt KEINE eigene WE ab, sondern überbringt nur eine fremde (FALSCH). § 164 Abs. 3 S. 1 BGB.",
    "src": "WPR Probeklausur C.11, § 164 BGB"
})

# C.12 - Richtig/Falsch MC (Offenkundigkeitsprinzip)
new_questions.append({
    "q": "Welche Aussagen bezüglich des Offenkundigkeitsprinzips sind richtig?",
    "o": [
        "Gibt der Vertreter nicht erkennbar an, in fremdem Namen zu handeln, kommt das Geschäft im Zweifel mit dem Vertreter selbst zustande (§ 164 Abs. 2 BGB).",
        "Beim 'Geschäft für den, den es angeht' (Bargeschäfte des täglichen Lebens) ist die Offenkundigkeit entbehrlich.",
        "Das Handeln in fremdem Namen muss stets ausdrücklich mündlich oder schriftlich erklärt werden; ein Handeln aus den Umständen ist ausgeschlossen.",
        "Eine Anfechtung der eigenen Erklärung des Vertreters wegen fehlenden Willens, im eigenen Namen zu handeln, ist nach § 164 Abs. 2 BGB ausgeschlossen."
    ],
    "c": 0,
    "s": "§ 164 Abs. 2: Kein Offenkundigkeitswillen → Geschäft mit Vertreter (RICHTIG). Bargeschäfte: Offenkundigkeit entbehrlich (RICHTIG). § 164 Abs. 1 S. 2: Kann sich auch aus den Umständen ergeben → nicht stets ausdrücklich (FALSCH). § 164 Abs. 2: Anfechtung ausgeschlossen (RICHTIG).",
    "src": "WPR Probeklausur C.12, § 164 BGB"
})

# C.13 - Richtig/Falsch (Voraussetzungen Stellvertretung)
new_questions.append({
    "q": "Welche Voraussetzungen müssen für eine wirksame Stellvertretung nach § 164 Abs. 1 BGB vorliegen?",
    "o": [
        "Zulässigkeit der Stellvertretung (kein höchstpersönliches Geschäft)",
        "Abgabe einer eigenen Willenserklärung durch den Vertreter",
        "Handeln im Namen des Vertretenen (Offenkundigkeit)",
        "Bestehen einer Vertretungsmacht (Vollmacht oder gesetzliche Vertretung)",
        "Die schriftliche Erteilung der Vollmacht auf einer Urkunde"
    ],
    "c": 0,
    "s": "Vier zwingende Voraussetzungen: (1) Zulässigkeit, (2) eigene WE des Vertreters, (3) Offenkundigkeit, (4) Vertretungsmacht. Schriftliche Vollmacht: NICHT zwingend → § 167 Abs. 2 BGB: formfrei.",
    "src": "WPR Probeklausur C.13, § 164 Abs. 1 BGB"
})

# C.14 - Sort (Prüfungsschema Vertretungsmacht)
new_questions.append({
    "t": "sort",
    "q": "Bringen Sie das Prüfungsschema der gesetzlichen/rechtsgeschäftlichen Vertretungsmacht in die richtige Reihenfolge (1–4):",
    "o": [
        "Vorliegen der Vertretungsmacht im Zeitpunkt des Vertreterhandelns",
        "Zulässigkeit der Vertretung",
        "Handeln im Namen des Vertretenen (Offenkundigkeit)",
        "Eigene Willenserklärung des Vertreters"
    ],
    "correctOrder": [1, 3, 2, 0],
    "s": "Prüfungsreihenfolge: (1) Zulässigkeit der Vertretung → (2) Eigene WE des Vertreters → (3) Offenkundigkeit → (4) Vorliegen der Vertretungsmacht im Zeitpunkt des Vertreterhandelns.",
    "src": "WPR Probeklausur C.14, §§ 164, 167 BGB"
})

# C.15 - MC (Irrtum Weißwein/Rotwein)
new_questions.append({
    "q": "Käufer K zeigt auf der Karte die Flasche 'Chateau No. 12' (18 €), geht aber fälschlicherweise davon aus, dass es ein spritziger Weißwein sei (es ist Rotwein). Was für ein Irrtum liegt vor?",
    "o": [
        "Erklärungsirrtum",
        "Inhaltsirrtum",
        "Eigenschaftsirrtum",
        "Unbeachtlicher Motivirrtum"
    ],
    "c": 1,
    "s": "Inhaltsirrtum (§ 119 Abs. 1 Alt. 1 BGB): K weiß genau was er sagt ('Chateau No. 12'), irrt sich aber über die BEDEUTUNG dieses Begriffs. Er dachte, es sei Weißwein. Klassischer Inhaltsirrtum. Kein Erklärungsirrtum (Versprechen). Kein Eigenschaftsirrtum (Weinart ist keine wesentliche Eigenschaft des Kaufgegenstands).",
    "src": "WPR Probeklausur C.15, § 119 BGB"
})

# C.16 - Fill-in-the-blank (Anfechtung)
new_questions.append({
    "t": "fitb",
    "q": "Füllen Sie die Lücken zum Thema Anfechtung korrekt aus!\n\nWird eine Willenserklärung erfolgreich angefochten, ist das Rechtsgeschäft von Anfang an als nichtig anzusehen. Man spricht von der sogenannten ________-Wirkung nach § ________ Abs. 1 BGB. Hat der Anfechtende die Anfechtung wegen eines Irrtums nach § 119 oder § 120 BGB erklärt, ist er dem anderen Teil nach § ________ Abs. 1 BGB zum Ersatz des Schadens verpflichtet, den der andere dadurch erleidet, dass er auf die Gültigkeit der Erklärung vertraut hat (________ Interesse). Dieser Schadensersatz ist begrenzt durch das sogenannte ________ Interesse. Die Anfechtungserklärung muss bei §§ 119, 120 BGB ohne schuldhaftes Zögern (________) erfolgen. Die Anfechtung ist spätestens ausgeschlossen, wenn seit der Abgabe der Willenserklärung ________ Jahre verstrichen sind.",
    "c": "ex-tunc; 142; 122; negatives; positives; unverzüglich; 10",
    "acceptable": ["ex-tunc", "142", "122", "negatives", "positives", "unverzüglich", "10"],
    "s": "Ex-tunc-Wirkung (Rückwirkung) nach § 142 Abs. 1 BGB. § 122 Abs. 1: Negatives Interesse (Vertrauensschaden). Positives Interesse = Erfüllungsinteresse (Obergrenze). Unverzüglich = ohne schuldhaftes Zögern (§ 121 Abs. 1 S. 1). Spätestens 10 Jahre (§ 121 Abs. 2 BGB).",
    "src": "WPR Probeklausur C.16, §§ 121, 122, 142 BGB"
})

# C.17 - MC (Kündigung E-Mail)
new_questions.append({
    "q": "Vermieter V möchte das Mietverhältnis wegen Eigenbedarfs kündigen. Er schickt M eine E-Mail mit der Kündigung. Erfüllt dies die Formvorgaben?",
    "o": [
        "Ja, E-Mail erfüllt die Textform, was bei Mietkündigungen ausreicht.",
        "Nein, die Kündigung von Wohnraummietverhältnissen bedarf gem. § 568 Abs. 1 BGB zwingend der Schriftform (§ 126 BGB), d.h. einer eigenhändigen handschriftlichen Unterzeichnung auf Papier.",
        "Ja, da Kündigungen im modernen Rechtsverkehr grundsätzlich formfrei möglich sind."
    ],
    "c": 1,
    "s": "§ 568 Abs. 1 BGB: Kündigung von Wohnraummietverhältnissen → SCHRIFFORM (§ 126 BGB) = eigenhändige handschriftliche Unterschrift auf Papier. E-Mail = nur Textform (§ 126b BGB) → NICHT ausreichend. Kündigung ist formnichtig (§ 125 S. 1 BGB).",
    "src": "WPR Probeklausur C.17, §§ 126, 568 BGB"
})

# C.18 - MC (Erklärungsirrtum Schreibblöcke)
new_questions.append({
    "q": "A vertippt sich bei einer Online-Bestellung von Schreibblöcken. Statt 10 gibt er versehentlich 100 ein. Er fechtet unverzüglich wegen Erklärungsirrtums an. In welchem Fall ist der Irrtum subjektiv und objektiv erheblich?",
    "o": [
        "A wollte tatsächlich nur 10 Blöcke bestellen (subjektiv) und ein verständiger Dritter hätte nicht das Zehnfache bestellt (objektiv).",
        "A stellt nachträglich fest, dass die Blöcke liniert statt kariert sind.",
        "A stellt fest, dass er die Blöcke im Laden um die Ecke 2 € günstiger bekommen hätte."
    ],
    "c": 0,
    "s": "§ 119 Abs. 1 BGB: Subjektive + objektive Erheblichkeit. Subjektiv: A wollte nur 10. Objektiv: Kein verständiger Dritter hätte 100 bestellt. Option 2+3 = Motivirrtümer → unbeachtlich.",
    "src": "WPR Probeklausur C.18, § 119 Abs. 1 BGB"
})

# C.19 - Fill-in-the-blank Gutachtenstil (Minderjähriger Jonas, Skateboard)
new_questions.append({
    "t": "fitb",
    "q": "Der 13-jährige Jonas (J) kauft im Laden des Händlers H ein Skateboard für 120 €. Er darf es sofort mitnehmen, soll aber in der darauffolgenden Woche zahlen. Er bekommt monatlich 40 € Taschengeld. Die Eltern verbieten den Kauf. H schickt einen Brief an die Eltern, die nicht antworten.\n\nH ________ gegen J einen ________ auf Zahlung von 120 € aus § ________ Abs. ________ BGB haben.\nA. Anspruch entstanden: Zwischen H und J müsste ein wirksamer ________ zustande gekommen sein. Dieser erfordert zwei übereinstimmende Willenserklärungen, namentlich Angebot und ________. Eine Einigung liegt vor.\n1. J ist mit 13 Jahren nach § 104 Nr. 1 BGB nicht geschäftsunfähig, aber nach § ________ BGB in der Geschäftsfähigkeit ________.\n2. Nach § 107 BGB bedarf der Minderjährige zu einer Willenserklärung, durch die er nicht lediglich einen ________ Vorteil erlangt, der vorherigen Zustimmung seiner gesetzlichen Vertreter. Ein Kaufvertrag ist für J rechtlich ________.\n3. Das Geschäft ist auch nicht nach § ________ BGB (Taschengeldparagraph) wirksam, da J den Kaufpreis nicht mit den ihm überlassenen Mitteln ________ hat.\n4. Der Vertrag ist somit zunächst ________ unwirksam. H fordert die Eltern gemäß § ________ Abs. 1 BGB zur Erklärung auf. Innerhalb von ________ Wochen keine Erklärung → Genehmigung als ________.\nB. Ergebnis: H ________ gegen J keinen Anspruch auf ________ von 120 €.",
    "c": "könnte; Anspruch; 433; 2; Kaufvertrag; Annahme; 106; beschränkt; rechtlich vorteilhaften; nachteilhaft; 110; bewirkt; schwebend; 108; zwei; verweigert; hat; Zahlung",
    "acceptable": ["könnte", "Anspruch", "433", "2", "Kaufvertrag", "Annahme", "106", "beschränkt", "rechtlich vorteilhaften", "nachteilhaft", "110", "bewirkt", "schwebend", "108", "zwei", "verweigert", "hat", "Zahlung"],
    "s": "H könnte Anspruch auf Zahlung aus § 433 Abs. 2 BGB haben. Kaufvertrag durch Angebot + Annahme. § 106 BGB: beschränkte Geschäftsfähigkeit. § 107: Einwilligung nötig, sofern nicht lediglich rechtlich vorteilhaft. Kaufvertrag = nachteilhaft. § 110: Taschengeldparagraph → nicht anwendbar bei Stundung. Schwebend unwirksam. § 108 Abs. 1: Genehmigung/Verweigerung. 2 Wochen Frist → Verweigert. Ergebnis: Kein Anspruch auf Zahlung.",
    "src": "WPR Probeklausur C.19, §§ 106, 107, 108, 110, 433 BGB"
})

# C.20 - MC (Verjährung Entstehung)
new_questions.append({
    "q": "Wann entsteht ein Anspruch im Sinne des Verjährungsrechts (§ 199 Abs. 1 Nr. 1 BGB)?",
    "o": [
        "Sobald er vom Gläubiger gerichtlich eingeklagt wurde.",
        "Sobald er fällig ist und im Wege der Klage geltend gemacht werden kann.",
        "Sobald der Schuldner schriftlich bestätigt, dass er die Schuld anerkennt.",
        "Sobald der zugrundeliegende Vertrag notariell beglaubigt wurde."
    ],
    "c": 1,
    "s": "§ 199 Abs. 1 Nr. 1 BGB: Anspruch entsteht mit Fälligkeit UND Möglichkeit der Klagegeltendmachung. Materiell-rechtliche Fälligkeit ist der maßgebliche Zeitpunkt.",
    "src": "WPR Probeklausur C.20, § 199 Abs. 1 BGB"
})

# C.21 - Richtig/Falsch MC (Verjährungseinrede)
new_questions.append({
    "q": "Welche Aussagen bezüglich der Einrede der Verjährung sind richtig/falsch?",
    "o": [
        "Die regelmäßige Verjährungsfrist beträgt drei Jahre (§ 195 BGB).",
        "Die regelmäßige Verjährungsfrist beginnt mit dem Schluss des Jahres (31.12. um 24:00 Uhr), in dem der Anspruch entstanden ist und der Gläubiger Kenntnis erlangt hat oder ohne grobe Fahrlässigkeit erlangen musste.",
        "Hat der Schuldner eine verjährte Schuld ohne Kenntnis der Verjährung bezahlt, kann er das Geld im Nachgang wegen ungerechtfertigter Bereicherung zurückfordern.",
        "Verhandlungen zwischen Gläubiger und Schuldner über den Anspruch führen zu einer Hemmung der Verjährung nach § 203 BGB."
    ],
    "c": 0,
    "s": "§ 195: Regelmäßige Verjährung = 3 Jahre (RICHTIG). § 199 Abs. 1: Beginn mit Schluss des Jahres der Entstehung + Kenntnis/ques (RICHTIG). § 214 Abs. 2: Rückforderung ausgeschlossen, auch bei Unkenntnis (FALSCH). § 203: Verhandlungen hemmen Verjährung (RICHTIG).",
    "src": "WPR Probeklausur C.21, §§ 195, 199, 203, 214 BGB"
})

# ============================================================
# Add all questions to wpr bank
# ============================================================
data['wpr'].extend(new_questions)

with open(DATA_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Added {len(new_questions)} WPR Probeklausur questions (B: 21, C: 21)")
print(f"New WPR total: {len(data['wpr'])}")
print(f"Grand total: {sum(len(qs) for qs in data.values())}")
