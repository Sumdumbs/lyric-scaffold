# _expand_banks.py — one-shot content expansion for mood/theme banks + article-collision fixes.
import json

P = "database.json"
db = json.load(open(P, encoding="utf-8"))

# ---------- 1. article-collision fixes (seeds must not add "the/a/an" before
# tokens whose bank entries already carry their own article) ----------
FIXES = [
    # (bank, mood/theme id, old, new)
    ("mood_seed_banks", "tender", "We (VERB-PAST) on the (PLACE) til the stars went (ADJECTIVE)", "We (VERB-PAST) on (PLACE) til the stars went (ADJECTIVE)"),
    ("mood_seed_banks", "haunted", "I hear you (VERB-ING) in the (PLACE) at night", "I hear you (VERB-ING) in (PLACE) at night"),
    ("mood_seed_banks", "defiant", "We gathered at (TIME) by the (PLACE)", "We gathered at (TIME) by (PLACE)"),
    ("mood_seed_banks", "defiant", "The (PERSON-PLURAL) say (VERB) — we say (VERB)", "(PERSON-PLURAL) say (VERB) — we say (VERB)"),
    ("mood_seed_banks", "defiant", "From the (PLACE) to the (PLACE), we (VERB)", "From (PLACE) to (PLACE), we (VERB)"),
    ("mood_seed_banks", "absurd", "A (PERSON) called my (NOUN) a (NOUN)", "(PERSON) called my (NOUN) a (NOUN)"),
    ("mood_seed_banks", "absurd", "The (PERSON-PLURAL) asked for my (NOUN) number", "(PERSON-PLURAL) asked for my (NOUN) number"),
    ("mood_seed_banks", "absurd", "And the (NOUN) (VERB-PAST) off into the (PLACE)", "And the (NOUN) (VERB-PAST) off into (PLACE)"),
    ("mood_seed_banks", "numb", "The (PERSON) talks, I (VERB), we both (VERB)", "(PERSON) talks, I (VERB), we both (VERB)"),
    ("theme_seed_banks", "wage-war", "The (PERSON) says the (NOUN) is in the mail", "(PERSON) says the (NOUN) is in the mail"),
    ("theme_seed_banks", "wage-war", "The (PERSON) says we're family — the (NOUN) says otherwise", "(PERSON) says we're family — the (NOUN) says otherwise"),
    ("theme_seed_banks", "rust", "The (PERSON) still waves at every car", "(PERSON) still waves at every car"),
    ("theme_seed_banks", "rust", "The (PERSON) keeps a stool warm for a ghost", "(PERSON) keeps a stool warm for a ghost"),
    ("theme_seed_banks", "love", "We (VERB-PAST) in the (PLACE) til (TIME)", "We (VERB-PAST) in (PLACE) til (TIME)"),
    ("theme_seed_banks", "grift", "The (PERSON) raised a (NOUN) and vanished", "(PERSON) raised a (NOUN) and vanished"),
    ("theme_seed_banks", "grift", "The (PERSON)'s an idea with a lease", "(PERSON)'s an idea with a lease"),
    ("theme_seed_banks", "revolt", "There's a (NOUN) outside the (PLACE)", "There's a (NOUN) outside (PLACE)"),
    ("theme_seed_banks", "revolt", "I carried a (NOUN) through the (PLACE)", "I carried a (NOUN) through (PLACE)"),
    ("theme_seed_banks", "revolt", "They sent the (PERSON-PLURAL) — we sent the (NOUN-PLURAL)", "They sent (PERSON-PLURAL) — we sent (NOUN-PLURAL)"),
    ("theme_seed_banks", "revolt", "The (NOUN-PLURAL) are in the (PLACE) tonight", "The (NOUN-PLURAL) are in (PLACE) tonight"),
    ("theme_seed_banks", "revolt", "Sing it (ADVERB-WAYS) — sing it in the (PLACE)", "Sing it (ADVERB-WAYS) — sing it in (PLACE)"),
    ("theme_seed_banks", "revolt", "The (PLACE) is quiet — we won", "(PLACE) is quiet — we won"),
    ("theme_seed_banks", "road", "Coffee at the (PLACE), then state lines", "Coffee at (PLACE), then state lines"),
    ("theme_seed_banks", "road", "The (PERSON) says the (NOUN) is three days that way", "(PERSON) says the (NOUN) is three days that way"),
    ("theme_seed_banks", "road", "Sell the (NOUN), keep the (NOUN) — see you at the (PLACE)", "Sell the (NOUN), keep the (NOUN) — see you at (PLACE)"),
]
missing = []
for bank, key, old, new in FIXES:
    found = 0
    for role in db[bank][key]:
        lines = db[bank][key][role]
        if not isinstance(lines, list):
            continue
        for i, s in enumerate(lines):
            if s == old:
                lines[i] = new
                found += 1
    if found != 1:
        missing.append((bank, key, old, found))
assert not missing, "FIXES mismatched: %r" % (missing,)
print("article-collision fixes applied:", len(FIXES))

# ---------- 2. word-bank expansions ----------
ADD_WORDS = {
    "mood_word_banks": {
        "furious": {
            "ADJECTIVE": ["livid", "short-fused", "incandescent", "grievance-holding"],
            "VERB": ["lunge", "snarl", "shred", "detonate"],
            "VERB-PAST": ["detonated", "shredded", "snarled", "clawed"],
            "VERB-ING": ["detonating", "shredding", "snarling", "clawing"],
            "ADVERB-WAYS": ["with the receipts in hand", "at the top of my lungs", "till the walls shake", "in the parking lot at noon"],
            "BODY-PART": ["my burning hands", "the hinge of my jaw"],
            "SOUND": ["a plate shattering", "sirens two blocks over", "a cabinet slammed at 3 a.m."],
        },
        "tender": {
            "ADJECTIVE": ["hushed", "sun-warmed", "freckled", "new"],
            "VERB": ["tuck", "stroke", "breathe", "tend"],
            "VERB-PAST": ["tucked", "stroked", "breathed", "tended"],
            "VERB-ING": ["tucking", "stroking", "breathing", "tending"],
            "ADVERB-WAYS": ["like a lullaby", "in the doorway light", "before anyone wakes", "with the window open"],
            "BODY-PART": ["eyelashes", "forehead", "the hollow of my throat"],
            "SOUND": ["a porch swing", "sheets shifting", "morning birds through glass", "a lullaby hummed wrong"],
        },
        "haunted": {
            "ADJECTIVE": ["unreturned", "weather-worn", "untethered", "visited"],
            "VERB": ["wander", "revisit", "whisper", "dissolve"],
            "VERB-PAST": ["wandered", "revisited", "whispered", "dissolved"],
            "VERB-ING": ["wandering", "revisiting", "whispering", "dissolving"],
            "ADVERB-WAYS": ["in your handwriting", "on the day you left", "behind the wallpaper", "through the static"],
            "BODY-PART": ["a collarbone like a shelf", "the pit of my stomach", "my clasped hands"],
            "SOUND": ["a train at 2 a.m.", "static between stations", "someone exhaling in the hall"],
        },
        "defiant": {
            "ADJECTIVE": ["unshaken", "banner-bright", "unransomed", "too-alive"],
            "VERB": ["hoist", "claim", "roar", "outshine"],
            "VERB-PAST": ["hoisted", "claimed", "roared", "outshone"],
            "VERB-ING": ["hoisting", "claiming", "roaring", "outshining"],
            "ADVERB-WAYS": ["five deep at the gate", "on the gravest shift", "while the cameras roll", "for as long as it takes"],
            "BODY-PART": ["my raised arm", "two feet planted", "my good eye"],
            "SOUND": ["a hundred voices on one note", "a gavel answered back", "the crowd before the doors"],
        },
        "absurd": {
            "ADJECTIVE": ["thrice-blessed", "gurney-adjacent", "weather-inappropriate", "pre-owned"],
            "VERB": ["skedaddle", "hoard", "slosh", "baste"],
            "VERB-PAST": ["skedaddled", "hoarded", "sloshed", "basted"],
            "VERB-ING": ["skedaddling", "hoarding", "sloshing", "basting"],
            "ADVERB-WAYS": ["in a trench coat", "at the potluck", "per the prophecy", "wearing two watches"],
            "BODY-PART": ["the third eyebrow", "the off-brand tooth"],
            "SOUND": ["a kazoo sounding retreat", "somebody's tamagotchi", "the fridge door arguing back"],
        },
        "numb": {
            "ADJECTIVE": ["off-brand", "unbothered", "involuntary", "quiet"],
            "VERB": ["blink", "carry", "continue", "log"],
            "VERB-PAST": ["blinked", "carried", "continued", "logged"],
            "VERB-ING": ["blinking", "carrying", "continuing", "logging"],
            "ADVERB-WAYS": ["at maintenance speed", "until further notice", "behind schedule", "with the lights off"],
            "BODY-PART": ["my resting face", "the back of my skull", "two flat feet"],
            "SOUND": ["a clock swallowing minutes", "the hum of the overheads", "a waiting room door"],
        },
    },
    "theme_word_banks": {
        "wage-war": {
            "NOUN": ["seniority", "a grievance", "mandatory overtime", "a two-week notice"],
            "NOUN-PLURAL": ["grievances", "seniority dates", "time-off denials", "safety violations", "clopen shifts"],
            "PERSON": ["the shop chairman", "the union clerk", "our recruiter", "the newbie"],
            "PERSON-PLURAL": ["the stewards", "the swing shift", "the fired ones"],
            "PLACE": ["the grievance room", "the time office", "the crew room", "the last dock"],
            "TIME": ["OT season", "peak season", "audit week", "the countdown to the weekend"],
        },
        "rust": {
            "NOUN": ["baling wire", "a church bell", "a drainage ditch", "a county sign"],
            "NOUN-PLURAL": ["tractors on cinder blocks", "barn cats", "church bells", "spray-paint tags"],
            "PERSON": ["the town gossip", "the feed-lot kid", "my ex's uncle", "the school-bus driver"],
            "PERSON-PLURAL": ["the farmers' widows", "the grain-truck convoy", "the church choir", "the PTA"],
            "PLACE": ["the emporium", "the FFA barn", "the four-way stop"],
            "TIME": ["golden hour", "planting season", "haying", "county fair week"],
        },
        "love": {
            "NOUN": ["a folded note", "your old t-shirt", "mismatched socks", "the good coffee", "a slow dance"],
            "NOUN-PLURAL": ["half-finished sentences", "morning birds", "cheap wine bottles", "photo-booth strips"],
            "PERSON": ["my best friend", "the one I shouldn't", "my date at midnight", "your mother"],
            "PERSON-PLURAL": ["the lovebirds upstairs", "the slow dancers", "the wedding party"],
            "PLACE": ["under the marquee", "the passenger seat", "your driveway", "the chapel steps"],
            "TIME": ["a slow Tuesday", "the first week of May", "high school", "after the dance"],
        },
        "grift": {
            "NOUN": ["an engagement funnel", "a valuation", "the lead investor", "virality", "an NDA"],
            "NOUN-PLURAL": ["board decks", "term sheets", "exit packages", "growth hacks", "eyeballs"],
            "PERSON": ["a UX guy", "the interim CEO", "the advisor", "the hired gun"],
            "PERSON-PLURAL": ["the VCs", "the accelerators", "the LinkedIn mob", "the retention team"],
            "PLACE": ["the demo day", "the coworking floor", "the mothership office", "the pitch room"],
            "TIME": ["the quiet period", "demo day", "acquisition season", "the blackout window"],
        },
        "revolt": {
            "NOUN": ["solidarity", "a rolling strike", "a sledgehammer", "the occupied lot"],
            "NOUN-PLURAL": ["sit-ins", "rolling strikes", "solidarity funds", "red banners", "march permits denied"],
            "PERSON": ["the student marshal", "the old-timer at the gate", "our youngest striker", "the dock captain"],
            "PERSON-PLURAL": ["the night-deposit picketers", "the food tent crew", "the tenants' council"],
            "PLACE": ["the assembly line", "the occupied lobby", "the courthouse steps", "the staging ground"],
            "TIME": ["the vote count", "midnight of the strike", "the general assembly", "the walkout horn"],
        },
        "road": {
            "NOUN": ["the open lane", "a dashboard hula girl", "the dirt cutoff", "curbside coffee"],
            "NOUN-PLURAL": ["highway mirages", "state-line signs", "roadside crosses", "tourist traps"],
            "PERSON": ["the fuel-truck driver", "the bus driver", "a hitchhiking preacher", "the toll-taker"],
            "PERSON-PLURAL": ["the bikers at the booth", "the truckers' wives", "the convoy east"],
            "PLACE": ["the rest-area light", "the hairpin", "the long grade", "the next truck stop"],
            "TIME": ["blue hour", "the last mile before dark", "rush hour", "Sunday traffic"],
        },
    },
}

def extend_list(existing, additions):
    seen = set(existing)
    for a in additions:
        if a not in seen:
            existing.append(a)
            seen.add(a)

for bank_name, moods in ADD_WORDS.items():
    for key, types in moods.items():
        for tok, words in types.items():
            extend_list(db[bank_name][key][tok], words)
print("word-bank expansions applied")

# ---------- 3. seed-sentence expansions ----------
ADD_SEEDS = {
    "mood_seed_banks": {
        "furious": {
            "intro": ["The (NOUN) had it coming since (NUMBER)", "I didn't start this — I'm (VERB-ING) it"],
            "verse": ["You can keep your (NOUN), keep your (NOUN-PLURAL), keep every (ADJECTIVE) sorry", "I've been (ADJECTIVE) since (PERSON) opened their (BODY-PART)", "Put my (NOUN) where they could see it — they (VERB-PAST) anyway", "Now I (VERB) in my sleep and wake up (VERB-ING)"],
            "prechorus": ["The (NOUN) is past talking", "Count it with me: (NUMBER)"],
            "chorus": ["I'll (VERB) the whole (PLACE) down with my (BODY-PART)", "Every (SOUND) is my name being called", "You wanted (ADJECTIVE) — here it is, (VERB-ING)", "Don't (VERB) me to my (NOUN) — my (NOUN) answers"],
            "bridge": ["Even (PERSON) crossed the (NOUN) to get away from me", "I tried (VERB-ING) it out; it (VERB-PAST) back"],
            "outro": ["Take the (NOUN-PLURAL), take the (NOUN) — take everything but the (NOUN)", "And I'll still be (ADJECTIVE) when the (NOUN) stops (VERB-ING)"],
            "refrain": ["That's (NUMBER) — and counting", "Step back from the (NOUN)"],
        },
        "tender": {
            "intro": ["You left the (NOUN) warm on my side", "(PERSON) said love looks like (VERB-ING) the (NOUN) without being asked"],
            "verse": ["You (VERB-PAST) the (NOUN) I was too (ADJECTIVE) to touch", "I keep your (NOUN-PLURAL) in the (NOUN) with the good (NOUN-PLURAL)", "(PLACE) smells like (TIME) and your (BODY-PART)", "Hold my (BODY-PART) — tell me the (NOUN) can wait"],
            "prechorus": ["If this is (ADJECTIVE), let it (VERB)", "One more (TIME) in your (BODY-PART)"],
            "chorus": ["I'd (VERB) the whole (NOUN) just to hear you (VERB)", "You are the (NOUN) under every (NOUN) I (VERB-PAST)", "Stay through the (ADJECTIVE) part — stay anyway", "Let me be the (NOUN) that holds the (NOUN) for you"],
            "bridge": ["Even the (SOUND) gets (ADJECTIVE) when you (VERB)", "I (VERB-PAST) your name into the (NOUN) and it rhymed"],
            "outro": ["Sleep, love — the (NOUN-PLURAL) can wait", "I'll be (VERB-ING) right here till (TIME)"],
            "refrain": ["You, (ADJECTIVE), you", "All my (NOUN-PLURAL) spell your name"],
        },
        "haunted": {
            "intro": ["They (VERB-PAST) the lights at (TIME) — I kept one burning", "There's a (NOUN) at the door that looks just like you"],
            "verse": ["I (VERB-PAST) every (NOUN) you ever touched — they're all (ADJECTIVE) now", "(PLACE) still has your (NOUN) in the wall", "I keep the (NOUN) charged, the (NOUN-PLURAL) folded, the porch light (ADJECTIVE)", "Some nights the (SOUND) is just you (VERB-ING) in the kitchen"],
            "prechorus": ["If I (VERB) real quiet, maybe you'll (VERB) back", "The (NOUN) knows your voice by heart"],
            "chorus": ["I'm still (VERB-ING) for a (NOUN) that isn't coming home", "Every (ADJECTIVE) room still says your name", "Come back (ADVERB-WAYS) — I don't care how", "The (NOUN) has forgotten you; I (VERB-PAST) not to"],
            "bridge": ["I (VERB-PAST) your (NOUN) in the ground; it keeps (VERB-ING)", "There's a (NOUN) missing from each of my (NOUN-PLURAL)"],
            "outro": ["Leave the (NOUN) on the (NOUN) — in case", "And (PLACE) keeps (VERB-ING) your name to itself"],
            "refrain": ["Still here, still (ADJECTIVE), still waiting", "You're the (NOUN) the house remembers"],
        },
        "defiant": {
            "intro": ["We came with (NOUN-PLURAL) and left with (NOUN-PLURAL)", "The (NOUN) was locked; we (VERB-PAST) anyway"],
            "verse": ["They (VERB-PAST) our (NOUN) — we (VERB-PAST) theirs right back", "Impossible, they said — (ADVERB-WAYS) is how we (VERB)", "Every (NOUN) they take, we plant a (NOUN)", "My (BODY-PART)'s tired; my (BODY-PART)'s loud"],
            "prechorus": ["This is the part where the (NOUN) breaks", "Who's with me — (ADVERB-WAYS)?"],
            "chorus": ["We're the (NOUN-PLURAL) they couldn't (VERB)", "Louder, (ADVERB-WAYS) — (PLACE) can't hear us yet", "We (VERB) for the (NOUN) we'll never (VERB-PAST)", "Sing it till the (NOUN) learns the words"],
            "bridge": ["Even (PERSON) is holding a (NOUN) now", "The (NOUN) said no — the (NOUN-PLURAL) said watch us"],
            "outro": ["We'll still be (VERB-ING) come (TIME)", "Goodnight, (NOUN) — we own the (NOUN) now"],
            "refrain": ["From (PLACE) to (PLACE), we (VERB)", "Never again — and this time, (ADJECTIVE)"],
        },
        "absurd": {
            "intro": ["The (NOUN) started it — the (NOUN) made it weird", "Per the prophecy, I (VERB) at dawn"],
            "verse": ["My (BODY-PART) owes the (NOUN) money", "I (VERB-PAST) the (NOUN) on a dare; it (VERB-PAST) back", "The (NOUN-PLURAL) are unionizing and naming me", "It was (ADJECTIVE) until the (NOUN) started (VERB-ING)"],
            "prechorus": ["If you (VERB) it, they will (VERB)", "Behold — the (ADJECTIVE) (NOUN)"],
            "chorus": ["Everybody (VERB) the (NOUN) till the (NOUN) (VERB-PAST) back", "It's (ADJECTIVE)! It's (ADJECTIVE)! It's a (NOUN)!", "(VERB) for your life — (ADVERB-WAYS)", "This is the (NOUN) we (VERB-PAST) about"],
            "bridge": ["The (NOUN) revealed itself to be (NUMBER) (NOUN-PLURAL)", "And lo, (PERSON-PLURAL) did (VERB)"],
            "outro": ["Thank you for (VERB-ING) the (NOUN)", "The (SOUND) means it's over — probably"],
            "refrain": ["Again, but (ADVERB-WAYS)", "(VERB) the (NOUN), (VERB) the (NOUN), (VERB) the (NOUN)"],
        },
        "numb": {
            "intro": ["(NUMBER) more (NOUN-PLURAL) and I can go home", "The (NOUN) is (ADJECTIVE) — same as always"],
            "verse": ["I (VERB-PAST) six hours in (PLACE) — in my defense, the (NOUN)", "Somebody asked how I was; I said (ADVERB-WAYS)", "The (NOUN) closes, the (NOUN) opens, I (VERB) in between", "I've been (VERB-ING) on autopilot since (TIME)"],
            "prechorus": ["Don't ask me to (VERB) — I'm (ADJECTIVE)", "If it happens, it (VERB)s"],
            "chorus": ["I'm here, I'm (ADJECTIVE), I'm here", "The (NOUN-PLURAL) blur into (NOUN-PLURAL)", "Same (NOUN), same (NOUN), same (ADJECTIVE) (NOUN)", "I'd (VERB) if I could find the (NOUN)"],
            "bridge": ["I used to (VERB) the (NOUN) — now I just (VERB) it", "The (SOUND), and the (SOUND), and then more (SOUND)"],
            "outro": ["And that's the whole (NOUN) — goodnight", "(PLACE) hums; I (VERB) along (ADVERB-WAYS)"],
            "refrain": ["Fine, (ADJECTIVE), fine", "Somebody (VERB) while I (VERB) — again"],
        },
    },
    "theme_seed_banks": {
        "wage-war": {
            "intro": ["Clock in, clock out, (NOUN) in between", "First shift: (NOUN)-flavored (NOUN)"],
            "verse": ["The (NOUN) said 'lean staffing' — I said (VERB) off", "Forty (NOUN-PLURAL) and a (ADJECTIVE) (NOUN) to show", "They (VERB-PAST) the schedule on a (TIME) again", "My (NOUN) still smells like (PLACE)"],
            "prechorus": ["One more (NOUN) and I'm (ADVERB-WAYS) out", "(PERSON)'s got my number — literally"],
            "chorus": ["We don't (VERB) for the (NOUN) — the (NOUN) (VERB)s us", "Clocked in (ADJECTIVE), clocked out (ADJECTIVE)", "Every (NOUN) I (VERB-PAST) went into that (NOUN)", "Someday the (NOUN) runs without us — and it will"],
            "bridge": ["(PERSON) used to carry a (NOUN) like the rest of us", "I (VERB-PAST) my (NOUN) for this — all (NUMBER) years of it"],
            "outro": ["Punch out — the (NOUN) knows the way home", "Leave the (NOUN) to the (NOUN-PLURAL)"],
            "refrain": ["Another (NOUN), another (NOUN), another (NOUN)", "The (NOUN) never stops; I just stop (VERB-ING) for it"],
        },
        "rust": {
            "intro": ["The (NOUN)'s still there — the town is, anyway", "(NUMBER) miles of (NOUN-PLURAL) and then home"],
            "verse": ["They closed the (NOUN) the year I (VERB-PAST) school", "(PERSON) still mows the (NOUN) that isn't theirs", "I (VERB) the (NOUN) past (PLACE) slow enough to remember", "The (NOUN-PLURAL) on the (NOUN) spell the year we left"],
            "prechorus": ["One more (TIME) and the (NOUN) turns to powder", "If the (NOUN) goes, the (NOUN-PLURAL) follow"],
            "chorus": ["We held on till the (NOUN) let go", "Same (NOUN), same (NOUN), different (ADJECTIVE) year", "(PLACE) still echoes when it's (ADJECTIVE)", "This town'd (VERB) if you let it — don't let it"],
            "bridge": ["I (VERB-PAST) my name in the (NOUN) outside (PLACE)", "Even (PERSON-PLURAL) wave like they're sorry now"],
            "outro": ["Drive slow — the (NOUN) is the last thing standing", "Take the (NOUN) with you; leave the (NOUN-PLURAL)"],
            "refrain": ["This town'll (VERB) you if you (VERB) it", "Home is the (NOUN) at the edge of the map"],
        },
        "love": {
            "intro": ["You (VERB) like the (NOUN) when the light's (ADJECTIVE)", "I (VERB-PAST) all week to (VERB) you (ADVERB-WAYS)"],
            "verse": ["You (VERB-PAST) the (NOUN) from my (BODY-PART) like it was yours", "I'd (VERB) your (NOUN-PLURAL) for the rest of my (NOUN-PLURAL)", "(PLACE) still has our initials in the paint", "You (VERB) me (ADJECTIVE) in the (TIME) light"],
            "prechorus": ["Kiss me (ADVERB-WAYS) before the (NOUN) ends", "If I (VERB) now, will you (VERB) with me"],
            "chorus": ["I'd (VERB) the whole (NOUN) away for one more (TIME)", "You're the (NOUN) in every (NOUN) I (VERB)", "All my (ADJECTIVE) (NOUN-PLURAL) have your name", "Stay — the (NOUN) can wait till (TIME)"],
            "bridge": ["I (VERB-PAST) your (NOUN) in my pocket; it's still there", "Even (PERSON) could see it from (PLACE)"],
            "outro": ["Keep the (NOUN) — it always looked better on you", "See you at (TIME), if the (NOUN) lets me"],
            "refrain": ["You and the (NOUN), you and the (NOUN), you", "As long as you'll (VERB) me, I'll (VERB)"],
        },
        "grift": {
            "intro": ["The (NOUN) is up (NUMBER) percent — of nothing", "Sign in with your (NOUN); we'll take it from there"],
            "verse": ["(PERSON) said 'move fast, (VERB) things' — I (VERB-PAST) my (NOUN)", "I (VERB-PAST) the (NOUN) and it (VERB-PAST) into (NUMBER) (NOUN-PLURAL)", "Your (NOUN) has been (ADJECTIVE) by the (NOUN)", "The (NOUN-PLURAL) are (VERB-ING); we're all (VERB-ING)"],
            "prechorus": ["The (NOUN) is trending (ADVERB-WAYS) again", "One more (NOUN) and we're (ADJECTIVE) for the quarter"],
            "chorus": ["We'll (VERB) our way to the top of the (NOUN)", "It's (ADJECTIVE) until somebody (VERB-PAST) the (NOUN)", "Growth at any cost — the cost was you", "The (NOUN) won't (VERB) itself; we'll (VERB) it"],
            "bridge": ["I (VERB-PAST) my (NOUN-PLURAL) on the idea; the idea (VERB-PAST)", "Even the (NOUN) has a (NOUN) now — we're all (VERB-ING)"],
            "outro": ["Log off — the (NOUN) keeps (VERB-ING) either way", "It was never about the (NOUN); it was the (NOUN)"],
            "refrain": ["Ticker's green, the (NOUN)'s cold", "Forever (ADJECTIVE), forever (VERB-ING)"],
        },
        "revolt": {
            "intro": ["They turned the (NOUN) off; we (VERB-PAST) the (NOUN) back on", "There's a (NOUN) on the door they can't (VERB) off"],
            "verse": ["We (VERB-PAST) the (NOUN) and held (PLACE)", "First (NUMBER) of us, then (NUMBER), then them", "(PERSON) crossed the line; we (VERB-PAST) wider", "Every (NOUN) we (VERB) builds the (NOUN) they fear"],
            "prechorus": ["The (NOUN) is set; the (NOUN-PLURAL) are coming", "When the (NOUN) starts, we (VERB)"],
            "chorus": ["We're the (NOUN-PLURAL) they printed flyers about", "From (PLACE) to (PLACE), the (NOUN) keeps (VERB-ING)", "Lock the (NOUN) — we've already (VERB-PAST) it", "Sing it (ADVERB-WAYS): (NOUN) for all"],
            "bridge": ["They (VERB-PAST) our (NOUN) and called it progress", "(PERSON-PLURAL) keep showing up — that's the (NOUN) of it"],
            "outro": ["The (SOUND) this morning was ours", "We'll still be (VERB-ING) when the (TIME) gets here"],
            "refrain": ["The (NOUN) belongs to the (NOUN-PLURAL) who (VERB-PAST) it", "One (NOUN), one (NOUN), one (NOUN)"],
        },
        "road": {
            "intro": ["(TIME), and the (NOUN) is still (ADJECTIVE)", "The tank's half full of (NOUN) and half of (NOUN)"],
            "verse": ["I (VERB-PAST) a (NUMBER)-mile (NOUN) to shake the (NOUN)", "(PERSON) waved me through without looking up", "One more (NOUN) and I'll (VERB) the state line", "The (NOUN-PLURAL) get (ADJECTIVE) past the county line"],
            "prechorus": ["Don't (VERB) home till the (NOUN) is (ADJECTIVE)", "Next stop: (PLACE)"],
            "chorus": ["The (NOUN) decides; the (NOUN) obeys", "Keep (VERB-ING) till the (NOUN-PLURAL) are gone", "The (NOUN) is the only (NOUN) I answer to", "We (VERB) north in the (ADJECTIVE) dark"],
            "bridge": ["Every (NOUN) I (VERB-PAST) is still (VERB-ING) with me", "The map lied — the (NOUN) told the truth"],
            "outro": ["And the (NOUN) keeps (VERB-ING) on without us", "One more (NOUN), then (PLACE)"],
            "refrain": ["Ten more miles and one more (NOUN)", "The road gives what the (NOUN) takes"],
        },
    },
}

for bank_name, moods in ADD_SEEDS.items():
    for key, roles in moods.items():
        for role, lines in roles.items():
            extend_list(db[bank_name][key][role], lines)
print("seed-sentence expansions applied")

# ---------- token grammar sanity: additions must not put articles before
# article-carrying token types ----------
import re
BAD = re.compile(r"\b(the|a|an)\s+\((PERSON|PERSON-PLURAL|PLACE)\)", re.I)
hits = []
def scan_lines(where, lines):
    if isinstance(lines, list):
        for s in lines:
            if isinstance(s, str) and BAD.search(s):
                hits.append((where, s))
for bank_name in ("seed_banks", "mood_seed_banks", "theme_seed_banks"):
    for key, roles in db[bank_name].items():
        if isinstance(roles, list):
            scan_lines(bank_name + "/" + key, roles)          # base seed_banks is flat
        else:
            for role, lines in roles.items():
                scan_lines(bank_name + "/" + key + "/" + role, lines)
assert not hits, "NEW article collisions introduced: %r" % (hits,)

json.dump(db, open(P, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("database.json written")

# quick stats
print("mood word types:", {m: sum(len(v) for v in db['mood_word_banks'][m].values()) for m in db['mood_word_banks']})
print("theme word types:", {t: sum(len(v) for v in db['theme_word_banks'][t].values()) for t in db['theme_word_banks']})
print("mood seed lines:", {m: sum(len(v) for v in db['mood_seed_banks'][m].values()) for m in db['mood_seed_banks']})
print("theme seed lines:", {t: sum(len(v) for v in db['theme_seed_banks'][t].values()) for t in db['theme_seed_banks']})
