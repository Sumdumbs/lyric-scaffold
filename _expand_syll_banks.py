# _expand_syll_banks.py — one-shot (2026-12-12): adds short/mid-length seed
# lines to every role bank so syllable-aware autofill has candidates inside
# the frameworks' target bands. Idempotent — dedupes, safe to rerun.
import json

NEW = {
    "intro": [
        "Cold (NOUN)",
        "Rain on the (NOUN)",
        "Same (NOUN) as last week",
        "(NUMBER) alarms and one (NOUN)",
        "First light, (ADJECTIVE) sky",
        "Nobody (VERB-PAST) today",
        "Morning comes (ADVERB-WAYS)",
        "Half a (NOUN) left",
        "The (SOUND) of the (NOUN)",
        "Quiet (NOUN), don't speak",
        "Six o'clock, still no (NOUN)",
        "(TIME) again, here I am",
    ],
    "verse": [
        "Rent's due (TIME) again",
        "I (VERB) on my break",
        "One (NOUN) in my pocket",
        "Boss says (VERB)",
        "Same (NOUN-PLURAL), different day",
        "The (NOUN) squeaks again",
        "I count the (NOUN-PLURAL)",
        "Late shift, low (NOUN)",
        "Turn the (NOUN), (VERB) the (NOUN)",
        "My (BODY-PART) knows the way",
        "Wages gone by (TIME)",
        "Take the (NOUN) home",
    ],
    "prechorus": [
        "Hold the (NOUN)",
        "Ready or not, they (VERB)",
        "One more time, let me (VERB)",
        "Don't blink, don't (VERB)",
        "Can you hear the (NOUN-PLURAL)?",
        "Say my name, say (NOUN)",
        "Now or never, (ADVERB-WAYS)",
        "Say the word, (VERB)",
        "Deep breath, (NOUN)",
        "Wait for it, now (VERB)",
    ],
    "chorus": [
        "We (VERB) loud, we (VERB) proud",
        "Sing it now, sing it (ADVERB-WAYS)",
        "Hold the (NOUN) high",
        "Lights up, (ADJECTIVE) night",
        "We are here, we are (ADJECTIVE)",
        "Louder than the (NOUN-PLURAL)",
        "This is our (NOUN)",
        "Raise your (BODY-PART) to the (NOUN)",
        "All night, we (VERB)",
        "Shout it (ADVERB-WAYS)",
    ],
    "bridge": [
        "I was (ADJECTIVE), you were (ADJECTIVE)",
        "What if I (VERB-PAST)?",
        "Stay with me, just (TIME)",
        "Remember the (NOUN)",
        "Once I (VERB-PAST) a (NOUN)",
        "Still (VERB-ING) in the (NOUN)",
        "Is it too late to (VERB)?",
        "One small (NOUN), one small (NOUN)",
        "Tell me the truth, tell me (ADVERB-WAYS)",
        "Someday the (NOUN-PLURAL) will (VERB)",
    ],
    "outro": [
        "Goodnight, (NOUN)",
        "Lights out, (ADVERB-WAYS)",
        "Let it (VERB)",
        "Keep the (NOUN) warm",
        "See you on the (NOUN)",
        "Walk on, (PERSON)",
        "That's all, (NOUN)",
        "Lift the (NOUN), lift the (NOUN)",
        "The end of the (NOUN)",
        "Done and (ADJECTIVE)",
    ],
    "refrain": [
        "Over and over, the (NOUN) goes",
        "Down to the (NOUN) we (VERB)",
        "Keep the (NOUN-PLURAL) ringing",
        "Same old (NOUN), same old (NOUN)",
        "Until the (NOUN) comes home",
        "On and on the (NOUN-PLURAL)",
        "It goes (ADVERB-WAYS) on",
        "Round and round the (NOUN)",
    ],
}

FLAVOR = {
    "mood": {
        "furious": {
            "intro": ["Hot from the first (NOUN)", "Up before the (NOUN)"],
            "verse": ["I (VERB) my teeth", "Hot under the (NOUN)"],
            "chorus": ["Burn it all, (ADVERB-WAYS)", "Rage till the (NOUN) breaks"],
            "bridge": ["I (VERB-PAST) the door", "Colder now, (ADVERB-WAYS)"],
            "outro": ["Still (VERB-ING)", "Ash and (NOUN-PLURAL)"],
        },
        "tender": {
            "intro": ["Warm like the (NOUN)", "Soft (NOUN), slow (NOUN)"],
            "verse": ["I kept your (NOUN) for you", "Gentle with the (NOUN-PLURAL)"],
            "bridge": ["Don't go, not (ADVERB-WAYS)", "I wrote you a (NOUN)"],
            "outro": ["Sleep now, (PERSON)", "Soft as (NOUN-PLURAL)"],
        },
        "haunted": {
            "intro": ["Cold wind, cold (NOUN)", "No (SOUND) tonight"],
            "verse": ["It follows me (ADVERB-WAYS)", "The (NOUN) knows my name"],
            "chorus": ["Voices in the (NOUN-PLURAL)", "I hear them (VERB-ING)"],
            "bridge": ["Was it ever (ADJECTIVE)?", "Morning won't (VERB)"],
            "outro": ["Gone by (TIME)", "Quiet on the (NOUN)"],
        },
        "defiant": {
            "intro": ["Still here, still (ADJECTIVE)", "Born (VERB-ING)"],
            "verse": ["I won't (VERB) for it", "Down once, up (NUMBER)"],
            "bridge": ["Even if the (NOUN) falls", "I'll (VERB) anyway"],
            "outro": ["Not today, (NOUN)", "Still standing (ADVERB-WAYS)"],
        },
        "absurd": {
            "intro": ["The (NOUN) hums flat", "What if the (NOUN)?"],
            "verse": ["My (NOUN) keeps (VERB-ING) me", "Two (NOUN-PLURAL), one hat"],
            "bridge": ["I dreamed the (NOUN) (VERB-PAST)", "Why is the (NOUN) blue?"],
            "outro": ["Well. That (VERB-PAST)", "Same time tomorrow, (NOUN)"],
        },
        "numb": {
            "intro": ["Gray morning, gray (NOUN)", "No sound, no (NOUN)"],
            "verse": ["Same (NOUN) every day", "Half awake, half (NOUN)"],
            "bridge": ["Too tired to (VERB)", "It's all (ADVERB-WAYS) now"],
            "outro": ["Lights on, nobody (VERB)", "Just the (NOUN), humming"],
        },
    },
    "theme": {
        "wage-war": {
            "intro": ["Breakroom (NOUN), stale", "Lunch bag, hard (NOUN)"],
            "verse": ["Back on the (NOUN) line", "Zeros on my (NOUN)"],
            "bridge": ["My (NOUN) hurts in (PLACE)", "They call it (NOUN)"],
            "outro": ["Clock out, (NOUN)", "Done for today, (NOUN)"],
        },
        "rust": {
            "intro": ["Dust on the (NOUN-PLURAL)", "Old sign, faded (ADJECTIVE)"],
            "verse": ["Twenty years, same (NOUN)", "Green paint under gray (NOUN)"],
            "chorus": ["It rusts, it (VERB-PAST)", "We don't fix (NOUN-PLURAL) anymore"],
            "bridge": ["Once this (NOUN) was (ADJECTIVE)", "Charcoal city, last (NOUN)"],
        },
        "love": {
            "bridge": ["Kiss me, then (VERB)", "Your (NOUN) on my (BODY-PART)"],
            "outro": ["Stay the night, (PERSON)", "One more (NOUN) with you"],
        },
        "grift": {
            "intro": ["Easy money, hard (NOUN)", "Shine the (NOUN), sell it"],
            "verse": ["Smile wide, take the (NOUN)", "Buy low, (VERB) high"],
            "bridge": ["It's all a (NOUN)", "Cut me in, (NUMBER) percent"],
            "outro": ["Count it twice, (VERB)", "Cash the (NOUN), run"],
        },
        "revolt": {
            "intro": ["Gather the (NOUN-PLURAL)", "First light, first (NOUN)"],
            "verse": ["Everyone (VERB)s at once", "Block the (NOUN), hold it"],
            "bridge": ["They can't (VERB) all of us", "No way (ADVERB-WAYS) but through"],
            "outro": ["One down, ten (VERB-ING)", "Until every (NOUN) falls"],
        },
        "road": {
            "intro": ["Full tank, no (NOUN)", "Exit (NUMBER), no lights"],
            "verse": ["Hundred miles of (NOUN-PLURAL)", "Truck stops smell like (PLACE)"],
            "outro": ["Headlights, then (NOUN)", "Ride on, (ADVERB-WAYS)"],
        },
    },
}

path = "database.json"
db = json.load(open(path, encoding="utf-8"))
for kind, flavors in FLAVOR.items():
    target = db["mood_seed_banks" if kind == "mood" else "theme_seed_banks"]
    for flavor, roles in flavors.items():
        for role, lines in roles.items():
            bank = target.setdefault(flavor, {}).setdefault(role, [])
            seen = set(bank)
            added = 0
            for l in lines:
                if l in seen:
                    print(f"skip {kind}/{flavor}/{role}: already in bank — {l}")
                    continue
                bank.append(l)
                seen.add(l)
                added += 1
            print(f"{kind}/{flavor}/{role}: +{added} -> {len(bank)} lines")
json.dump(db, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("database.json written")
