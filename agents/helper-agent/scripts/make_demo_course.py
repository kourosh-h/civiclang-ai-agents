"""Write the small demo course in data/demo.

The demo course is invented for this repository. It is not CivicLang course
material: every lesson, rule text, example and word below was written only to
show how the helper agent works. Its file format is also made for this
repository, so the index, the tests and CI run without private files.

    python scripts/make_demo_course.py
"""

import json
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "data" / "demo"
CHECKED = "2026-12-03"
SOURCES = [
    ["OPH: National Certificates of Language Proficiency (YKI)", "https://www.oph.fi/en/national-certificates-language-proficiency-yki"],
    ["OPH: Registering for a YKI test", "https://www.oph.fi/en/education-and-qualifications/registering-yki-test"],
    ["Migri: Language skills for citizenship", "https://migri.fi/en/language-skills"],
]




def rule(rid, target, en, why, text, pattern, examples, mistakes):
    return {"id": rid, "title": en, "title_target": target, "why": why, "rule": text, "pattern": pattern,
            "examples": [list(e) for e in examples], "mistakes": [list(m) for m in mistakes]}


rules = [
    rule("G01", "Verbet på plats två", "Verb second (V2) in main clauses",
         "Word order is the mistake a reader notices first. With the verb in place two, short sentences already sound right.",
         "In a main clause the verb with tense comes in place two. Place one can be the subject, a time word, a place "
         "or a whole clause. When something other than the subject comes first, the subject moves to after the verb, "
         "so the verb comes before the subject.",
         "PLACE 1 + VERB + SUBJECT + REST",
         [("På lördag spelar vi fotboll.", "On Saturday we play football."),
          ("Efter lunchen läser hon en bok.", "After lunch she reads a book.")],
         [("På lördag vi spelar fotboll.", "På lördag spelar vi fotboll.", "The time phrase comes first, so the verb comes next and the subject after it.")]),
    rule("G14", "Frågor med ja eller nej", "Yes/no questions",
         "Questions are part of every conversation task.",
         "A yes/no question starts with the verb, and the subject comes right after it.",
         "VERB + SUBJECT + REST ?",
         [("Talar du svenska?", "Do you speak Swedish?"), ("Har ni en karta?", "Do you have a map?")],
         [("Du talar svenska?", "Talar du svenska?", "In a written question the verb comes first.")]),
    rule("G03", "Inte i bisatser", "Where inte goes in a subordinate clause",
         "Clauses with att, som and eftersom are common in opinion texts.",
         "In a subordinate clause (after att, som, eftersom, om, när) inte and other short adverbs come before the verb.",
         "ATT + SUBJECT + INTE + VERB",
         [("Hon säger att hon inte har tid.", "She says that she does not have time.")],
         [("Hon säger att hon har inte tid.", "Hon säger att hon inte har tid.", "In an att-clause inte comes before the verb.")]),
    rule("G11", "Preteritum och perfekt", "Past and perfect tense",
         "Stories about yesterday and about life experience need different forms.",
         "Use the past (preteritum) for a finished time: i går, förra veckan. Use the perfect (har + supine) for "
         "experience or a result that matters now.",
         "HAR + SUPINE",
         [("I går lagade jag soppa.", "Yesterday I made soup."), ("Jag har aldrig sett snö.", "I have never seen snow.")],
         [("I går har jag lagat soppa.", "I går lagade jag soppa.", "A finished time word needs the past tense.")]),
    rule("G13", "Starka verb", "Irregular (strong) verbs",
         "The most common verbs are often irregular.",
         "Strong verbs change their vowel in the past and the supine, for example springa, sprang, sprungit.",
         "INFINITIVE – PAST – SUPINE",
         [("Hon sprang hem.", "She ran home."), ("Vi har druckit kaffe.", "We have drunk coffee.")],
         [("Hon springde hem.", "Hon sprang hem.", "Springa is a strong verb: the past is sprang.")]),
    rule("G06", "Hjälpverb utan att", "Helper verbs without att",
         "Learners often add att where it does not belong.",
         "After helper verbs such as kan, vill, måste, ska and får the next verb comes in the infinitive without att.",
         "HELPER VERB + INFINITIVE",
         [("Jag kan cykla.", "I can ride a bike."), ("Vi måste gå nu.", "We must go now.")],
         [("Vi måste att gå nu.", "Vi måste gå nu.", "No att after a helper verb.")]),
    rule("G16", "Framtid", "Talking about the future",
         "Plans and invitations appear in many writing tasks.",
         "Use ska for a plan, kommer att for a prediction, or the present tense with a time word.",
         "SKA + INFINITIVE / KOMMER ATT + INFINITIVE",
         [("I morgon ska jag handla.", "Tomorrow I am going to shop."), ("Det kommer att regna.", "It will rain.")],
         [("Det kommer regna i morgon bitti.", "Det kommer att regna i morgon bitti.", "In careful writing keep att after kommer.")]),
    rule("G08", "En eller ett", "en or ett: noun gender",
         "The gender of a noun decides the endings of articles and adjectives.",
         "Every noun is either an en-word or an ett-word. Learn each noun with its article. The definite form adds "
         "-en or -et at the end: en stol, stolen; ett bord, bordet.",
         "EN/ETT + NOUN → NOUN-EN/-ET",
         [("ett äpple, äpplet", "an apple, the apple"), ("en stol, stolen", "a chair, the chair")],
         [("en bord", "ett bord", "Bord is an ett-word.")]),
    rule("G15", "Adjektivets former", "Adjective agreement",
         "Adjectives follow the noun's gender and number.",
         "After an ett-word an adjective takes -t; in the plural it takes -a: en röd bil, ett rött hus, röda bilar.",
         "EN + ADJ / ETT + ADJ-T / ADJ-A (plural)",
         [("ett stort rum", "a big room"), ("nya skor", "new shoes")],
         [("ett stor rum", "ett stort rum", "After ett the adjective takes -t.")]),
    rule("G12", "Sin eller hans", "sin or hans",
         "This choice changes the meaning of the sentence.",
         "Use sin/sitt/sina when the owner is the subject of the same clause; use hans or hennes for someone else.",
         "SUBJECT ... SIN",
         [("Lena ringer sin syster.", "Lena calls her (own) sister.")],
         [("Lena ringer hennes syster.", "Lena ringer sin syster.", "Lena owns the sister and is the subject, so use sin.")]),
    rule("G04", "Tid med i, på och om", "Prepositions of time",
         "Small words of time are easy to mix up.",
         "Use i for a past amount of time (i två år), på for a negative or for weekdays (på måndag), and om for the "
         "future (om en vecka).",
         "I / PÅ / OM + TIME",
         [("Vi ses om en vecka.", "See you in a week.")],
         [("Vi ses i en vecka.", "Vi ses om en vecka.", "Future time takes om.")]),
    rule("G10", "Bindeord", "Linking words",
         "Linking words make a text easy to follow and raise the writing grade.",
         "Use words such as först, sedan, dessutom, därför and till sist to show the order of ideas.",
         "LINKING WORD (place 1) + VERB + SUBJECT",
         [("Därför stannar jag hemma.", "That is why I stay at home.")],
         [("Därför jag stannar hemma.", "Därför stannar jag hemma.", "A linking word at the start is place one.")]),
    rule("G05", "Reflexiva verb", "Reflexive verbs",
         "Feelings and daily routines often use reflexive verbs.",
         "Some verbs take a reflexive pronoun: jag känner mig, du lägger dig, hon klär på sig.",
         "VERB + MIG/DIG/SIG",
         [("Jag känner mig pigg.", "I feel awake.")],
         [("Jag känner pigg.", "Jag känner mig pigg.", "Känna needs mig here.")]),
    rule("G02", "Partikelverb", "Particle verbs",
         "A small particle can change the meaning of a verb.",
         "In a particle verb the stress falls on the particle: hälsa på (visit), tycka om (like).",
         "VERB + PARTICLE",
         [("Vi hälsar på mormor.", "We visit grandma.")],
         [("Jag tycker musik.", "Jag tycker om musik.", "Like is tycka om.")]),
    rule("G09", "Passiv", "The passive",
         "Notices and news texts use the passive.",
         "Form the passive with -s on the verb (dörren öppnas) or with bli + participle (dörren blev öppnad).",
         "VERB-S / BLI + PARTICIPLE",
         [("Butiken stängs klockan åtta.", "The shop closes at eight.")],
         [("Butiken stänger av personalen.", "Butiken stängs av personalen.", "Use -s for the passive.")]),
    rule("G07", "Artiga frågor", "Polite requests",
         "Formal messages need a polite tone.",
         "Use skulle du kunna, skulle ni kunna or jag skulle vilja to ask politely.",
         "SKULLE + SUBJECT + KUNNA + INFINITIVE",
         [("Skulle du kunna hjälpa mig?", "Could you help me?")],
         [("Hjälp mig nu.", "Skulle du kunna hjälpa mig?", "A request to a stranger needs a polite form.")]),
]

units = [
    ("U01", "Hello and messages", "Hej och meddelanden", ["greet people", "write a short message"], [
        ("Greetings", "Hälsningar", "Say hello and goodbye in different situations.", ["G01"]),
        ("Introduce yourself", "Presentera dig", "Your name, where you live and what you do.", ["G01"]),
        ("Start and end a message", "Börja och avsluta ett meddelande", "How to start and end a message to a friend: a greeting, one line of news and a closing line.", []),
        ("Ask a question", "Ställ en fråga", "Yes/no questions with the verb first.", ["G14"]),
        ("Numbers and times", "Siffror och tider", "Say a time and a phone number.", []),
        ("Days of the week", "Veckodagar", "Plan a meeting on a weekday.", ["G04"]),
        ("A short note", "En kort lapp", "Leave a note for a neighbour.", ["G06"]),
    ]),
    ("U02", "Home and family", "Hem och familj", ["talk about family", "describe a home"], [
        ("My family", "Min familj", "Words for family members and how to describe them.", ["G12"]),
        ("Rooms and furniture", "Rum och möbler", "en and ett words in the home.", ["G08"]),
        ("Big and small", "Stor och liten", "Adjectives after en and ett words.", ["G15"]),
        ("A weekend story", "En helgberättelse", "Tell what you did at the weekend in the past tense.", ["G11"]),
        ("Irregular verbs at home", "Starka verb hemma", "Common strong verbs in daily life.", ["G13"]),
        ("Feelings", "Känslor", "Say how you feel with reflexive verbs.", ["G05"]),
        ("Visiting relatives", "Hälsa på släkten", "Particle verbs for visits.", ["G02"]),
    ]),
    ("U03", "Work and plans", "Arbete och planer", ["talk about work", "make plans"], [
        ("My job", "Mitt jobb", "Describe a working day.", ["G01"]),
        ("Plans for next week", "Planer för nästa vecka", "Talk about the future with ska.", ["G16"]),
        ("At the office", "På kontoret", "Notices and the passive.", ["G09"]),
        ("Asking for help", "Be om hjälp", "Polite requests to a colleague.", ["G07"]),
        ("Giving reasons", "Ge skäl", "Clauses with eftersom and inte.", ["G03"]),
        ("Ordering ideas", "Ordna tankar", "Linking words in a short text.", ["G10"]),
        ("A formal email", "Ett formellt mejl", "Write to an office in a polite tone.", ["G07"]),
    ]),
    ("U04", "Health and services", "Hälsa och service", ["book an appointment", "make a complaint"], [
        ("At the health center", "På hälsocentralen", "Book a time and describe a problem.", ["G07"]),
        ("At the pharmacy", "På apoteket", "Ask for advice about medicine.", ["G14"]),
        ("Opening hours", "Öppettider", "Read a notice about opening hours.", ["G09"]),
        ("A complaint", "Ett klagomål", "Write a short formal complaint.", ["G10"]),
        ("On the phone", "I telefon", "Make a phone call to a service.", ["G06"]),
        ("Last year", "Förra året", "Talk about experiences with the perfect.", ["G11"]),
        ("Review: word order", "Repetition: ordföljd", "Practise verb second in longer sentences.", ["G01"]),
    ]),
]


course = {
    "format": "demo-course/1",
    "note": "Invented demo course. Not CivicLang course material.",
    "phases": [{"id": "start", "title": "Start", "units": ["U01", "U02"]},
               {"id": "build", "title": "Build", "units": ["U03", "U04"]}],
    "units": [{"id": uid, "title": en, "title_target": tsv, "goals": goals,
               "lessons": [{"id": f"{uid}-{i}", "title": t_en, "title_target": t_sv, "summary": summary, "rules": rs,
                            "task": f"Write two sentences about: {t_en.lower()}."}
                           for i, (t_en, t_sv, summary, rs) in enumerate(lessons, 1)]}
              for uid, en, tsv, goals, lessons in units],
    "rules": rules,
    "test_facts": {
        "checked": CHECKED, "sources": SOURCES,
        "overview": ["The intermediate test has four parts: reading, writing, listening and speaking.",
                     "Each part gets its own level. At intermediate level the result is below 3, 3 or 4.",
                     "For citizenship a level 3 in an accepted pair of parts is needed. The Migri page lists the pairs."],
        "parts": {
            "reading": {"name": "Reading", "name_target": "Textförståelse", "minutes": 60, "tasks": "Short and long texts with questions."},
            "writing": {"name": "Writing", "name_target": "Skriftlig framställning", "minutes": 55, "tasks": "Three tasks: an informal message, an opinion text and a formal message."},
            "listening": {"name": "Listening", "name_target": "Talförståelse", "minutes": 35, "tasks": "Recordings with questions."},
            "speaking": {"name": "Speaking", "name_target": "Muntlig framställning", "minutes": 25, "tasks": "Answers to everyday situations, recorded on a computer."},
        },
        "dates": ["Test days and registration times are on the OPH page.", "Registration is binding."],
        "levels": ["Level 3: everyday situations and short clear texts.", "Level 4: longer texts and reasons for an opinion."],
    },
    "guides": [
        {"id": "pronunciation", "title": "Pronouncing å, ä and ö", "lines": ["å is close to the o in more, ä to the e in bed, ö to the u in fur."]},
        {"id": "examday", "title": "What to bring on exam day", "lines": ["An ID card or a passport, a drink of water, and time to arrive early."]},
        {"id": "section-reading", "title": "How to pass reading", "lines": ["Read the questions first, then the text.", "Underline the key words."]},
        {"id": "section-writing", "title": "How to pass writing", "lines": ["Three tasks in one session: informal, opinion and formal.", "Plan each text for two minutes."]},
        {"id": "section-listening", "title": "How to pass listening", "lines": ["Read the questions before the recording starts."]},
        {"id": "section-speaking", "title": "How to pass speaking", "lines": ["A simple answer is better than silence."]},
    ],
    "writing": [
        {"id": "TPL-I", "title": "Writing template: informal message to a friend", "lines": ["A message to a friend about news, an invitation or thanks.", "70–100 words, about 15 minutes.", "Greeting: Hej Maja!", "Closing: Hörs snart!"]},
        {"id": "TPL-O", "title": "Writing template: opinion text", "lines": ["An opinion with reasons.", "100–130 words, about 20 minutes.", "Opinion: Jag anser att ..."]},
        {"id": "TPL-F", "title": "Writing template: formal message or complaint", "lines": ["A complaint or a request to an office or a company.", "80–110 words, about 20 minutes.", "Closing: Med vänlig hälsning"]},
    ],
    "speaking": [
        {"id": "strategies", "title": "Speaking strategies", "lines": ["Keep going: describe a lost word with other words.", "Buy time with a short filler while thinking."]},
        {"id": "fillers", "title": "Fillers", "lines": ["Alltså ... = Well ...", "Hur ska jag säga ... = How shall I put it ..."]},
        {"id": "SK1", "title": "Speaking plan: tell a short story", "lines": ["When: I somras ...", "What: Vi åkte ..."]},
        {"id": "SK2", "title": "Speaking plan: give an opinion", "lines": ["Opinion: Jag tycker att ...", "Reason: eftersom ..."]},
    ],
    "tips": [
        {"prefix": "tip", "kind": "tip", "items": [
            {"id": f"T{i:02d}", "title": f"{part.title()} tip: {title}", "lines": [tip]}
            for i, (part, title, tip) in enumerate([
                ("reading", "Questions first", "Read the questions before the text, to know what to look for."),
                ("reading", "Key words", "Find the words of the question that also appear in the text."),
                ("writing", "Count the points", "Tick each point of the task once it is answered."),
                ("writing", "Check the verb", "After writing, check that each main clause has the verb in place two."),
                ("listening", "Predict", "Guess the topic from the title before the recording starts."),
                ("listening", "Numbers", "Write numbers and times down at once."),
                ("speaking", "Simple is fine", "A clear simple sentence is better than a long unclear one."),
                ("speaking", "Practice aloud", "Say the answers aloud every day, even for two minutes."),
                ("speaking", "Out of words", "When there is nothing more to say, give an example from daily life."),
                ("writing", "Polite tone", "A formal message uses skulle ni kunna instead of a command."),
            ], 1)]},
        {"prefix": "know", "kind": "tip", "items": [
            {"id": "level4s", "title": "Speaking at level 4", "lines": ["Give reasons and examples, and keep speaking until the time ends."]},
            {"id": "time", "title": "Use the whole time", "lines": ["The last minutes of each part are for checking the answers."]}]},
        {"prefix": "wskill", "kind": "writing", "items": [
            {"id": "link", "title": "Writing skill: linking ideas", "lines": ["Först, sedan, dessutom and till sist put ideas in order."]},
            {"id": "reg", "title": "Writing skill: formal or informal", "lines": ["Du or ni follows the reader."]}]},
    ],
    "mistakes": [
        ["word order", "Sedan vi åkte till stranden.", "Sedan åkte vi till stranden.", "When a linking word like sedan comes first, the verb comes next."],
        ["negation", "Jag vet att det är inte lätt.", "Jag vet att det inte är lätt.", "In an att-clause inte comes before the verb."],
        ["prepositions", "Jag bor här sedan två år.", "Jag har bott här i två år.", "The perfect and i for a period up to now."],
    ],
    "phrases": [
        {"id": "PB01", "title": "Starting a message", "items": [["Hej! Hur mår du?", "Hi! How are you?"]]},
        {"id": "PB02", "title": "Ending a message", "items": [["Ha det bra!", "Take care!"]]},
        {"id": "PB03", "title": "Giving an opinion", "items": [["Enligt min åsikt ...", "In my opinion ..."]]},
        {"id": "PB04", "title": "Polite requests", "items": [["Skulle ni kunna svara snart?", "Could you reply soon?"]]},
    ],
    "models": [
        {"id": "M1", "title": "Invitation to a friend", "target": "Hej Maja! På fredag har jag kalas. Vill du komma? Hörs snart!", "en": "Hi Maja! On Friday I have a party. Do you want to come? Talk soon!"},
        {"id": "M2", "title": "Complaint about a delivery", "target": "Hej, paketet kom inte i tid. Skulle ni kunna skicka det igen? Med vänlig hälsning, Sam", "en": "Hello, the parcel did not arrive on time. Could you send it again? Kind regards, Sam"},
    ],
    "words": [
        {"target": "en familj", "en": "a family", "pos": "noun", "forms": {"definite": "familjen", "plural": "familjer"}, "example": "Vi är en stor familj.", "example_en": "We are a big family.", "deck": "Family"},
        {"target": "en syster", "en": "a sister", "pos": "noun", "forms": {"definite": "systern", "plural": "systrar"}, "example": "Min syster bor i Vasa.", "example_en": "My sister lives in Vaasa.", "deck": "Family"},
        {"target": "en bror", "en": "a brother", "pos": "noun", "forms": {"definite": "brodern", "plural": "bröder"}, "example": "Min bror spelar gitarr.", "example_en": "My brother plays the guitar.", "deck": "Family"},
        {"target": "ett barn", "en": "a child", "pos": "noun", "forms": {"definite": "barnet", "plural": "barn"}, "example": "Barnet sover.", "example_en": "The child is sleeping.", "deck": "Family"},
        {"target": "ett bord", "en": "a table", "pos": "noun", "forms": {"definite": "bordet", "plural": "bord"}, "example": "Bordet är rent.", "example_en": "The table is clean.", "deck": "At home"},
        {"target": "en stol", "en": "a chair", "pos": "noun", "forms": {"definite": "stolen", "plural": "stolar"}, "example": "Stolen är ny.", "example_en": "The chair is new.", "deck": "At home"},
        {"target": "springa", "en": "to run", "pos": "verb", "forms": {"present": "springer", "past": "sprang", "supine": "sprungit"}, "example": "Hon springer varje morgon.", "example_en": "She runs every morning.", "deck": "Verbs"},
        {"target": "dricka", "en": "to drink", "pos": "verb", "forms": {"present": "dricker", "past": "drack", "supine": "druckit"}, "example": "Vi dricker te.", "example_en": "We drink tea.", "deck": "Verbs"},
    ],
}

out.mkdir(parents=True, exist_ok=True)
(out / "demo-course.json").write_text(json.dumps(course, ensure_ascii=False, indent=1), encoding="utf-8")
(out / "README.md").write_text(
    "# Demo course\n\nInvented for this repository by `scripts/make_demo_course.py`. It is not CivicLang course "
    "material, and its format is made for this repository. It lets the index, the tests and CI run without "
    "private data.\n", encoding="utf-8")
print("demo course written to", out / "demo-course.json")
