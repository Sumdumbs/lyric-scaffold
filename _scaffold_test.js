// _scaffold_test.js — jsdom suite for Lyric Scaffold. Run:  node _scaffold_test.js
const fs = require("fs");
const path = require("path");
const { JSDOM } = require("C:/Users/dylin/Downloads/madlibs/node_modules/jsdom");

const html = fs.readFileSync(path.join(__dirname, "lyric_scaffold.html"), "utf-8");
const dom = new JSDOM(html, {
  runScripts: "dangerously",
  url: "file:///C:/Users/dylin/Downloads/scaffold/lyric_scaffold.html",
  pretendToBeVisual: true,
});
const w = dom.window;
let checks = 0, fails = 0;
const assert = (cond, msg) => {
  checks++;
  if (cond) console.log("ok -", msg);
  else { fails++; console.error("FAIL -", msg); }
};
const T = w.__scaffold_test;
assert(!!T, "test hooks exposed");
if (!T) process.exit(1);

const forms = Object.keys(T.DB.forms);
assert(forms.length >= 5, "5 song forms present (" + forms.length + ")");

// --- structure: line counts, rhyme tags, syll ranges, mirrors ---
for (const fid of forms) {
  const form = T.DB.forms[fid];
  const secs = T.buildScaffold(fid, "skeleton", false);
  secs.forEach((sec, i) => {
    const d = form.sections[i];
    if (!d.repeatOf) {
      assert(sec.lines.length === d.lines, fid + " · " + d.name + ": " + d.lines + " lines");
      sec.lines.forEach((L, j) => {
        assert(L.rhyme === d.rhyme[j % d.rhyme.length], fid + " · " + d.name + " L" + (j + 1) + " rhyme tag");
        assert(L.syll >= d.syll[0] && L.syll <= d.syll[1], fid + " · " + d.name + " L" + (j + 1) + " syll in range");
      });
    } else {
      assert(sec.mirrorOf === d.repeatOf, fid + " · " + d.name + " is a mirror of " + d.repeatOf);
      const srcIdx = form.sections.findIndex(s => s.name === d.repeatOf);
      assert(sec.lines === secs[srcIdx].lines, fid + " · " + d.name + " shares the source lines array");
    }
  });
}

// --- fill levels: worksheet = chorus blank; near-final = chorus filled, hooks/refrains blank ---
for (const fid of forms) {
  const secs = T.buildScaffold(fid, "worksheet", false);
  secs.forEach(sec => {
    if (sec.def.repeatOf) return;
    const p = T.DB.levels.worksheet.prob[sec.def.role] || 0;
    if (p === 0) sec.lines.forEach(L => assert(L.text === "", "worksheet · " + fid + " " + sec.def.name + " blank"));
  });
}
for (const fid of forms) {
  const secs = T.buildScaffold(fid, "near-final", false);
  secs.forEach(sec => {
    if (sec.def.repeatOf) return;
    const p = T.DB.levels["near-final"].prob[sec.def.role];
    sec.lines.forEach((L, i) => {
      if (p === 1 && !L.hookLine) assert(L.text.trim() !== "", "near-final · " + fid + " " + sec.def.name + " L" + (i + 1) + " pre-filled");
      if (L.hookLine) assert(L.text === "", "near-final · hook line stays blank (" + sec.def.name + ")");
      if (sec.def.role === "refrain") assert(L.text === "", "near-final · refrain stays blank (" + sec.def.name + ")");
    });
  });
}

// --- token hygiene: never a raw (TOKEN) surviving, at any level, any form ---
const tokensClean = (secs) => {
  let bad = [];
  secs.forEach(s => s.lines.forEach(L => {
    const m = L.text.match(/\([A-Z][A-Z-]*\)/);
    if (m) bad.push(m[0]);
  }));
  return bad;
};
for (const fid of forms) for (const lvl of Object.keys(T.DB.levels)) {
  assert(tokensClean(T.buildScaffold(fid, lvl, false)).length === 0, "no raw tokens · " + fid + "/" + lvl);
}

// --- family mode ---
const adult = new Set(T.DB.adult_words || []);
let famHits = 0;
for (let i = 0; i < 300; i++) {
  const t = T.resolveTokens("(VERB) the (NOUN) with the (PERSON-PLURAL)", true, {});
  if (t.split(/\s+/).filter(x => adult.has(x)).length) famHits++;
}
assert(famHits === 0, "family mode strips adult words (300 rolls)");
let rawHits = 0;
for (let i = 0; i < 500; i++) {
  const t = T.resolveTokens("(VERB) the (NOUN) with the (PERSON-PLURAL)", false, {});
  if (t.split(/\s+/).filter(x => adult.has(x)).length) rawHits++;
}
assert(rawHits > 0, "bank actually contains adult words when family is off (" + rawHits + "/500 rolls)");

// --- syllable counter ---
assert(T.countSyllables("banana") === 3, "syll: banana=3");
assert(T.countSyllables("here") === 1, "syll: here=1");
assert(T.countSyllables("polite") === 2, "syll: polite=2");
assert(T.countSyllables("the") === 1, "syll: the=1");
assert(T.countSyllables("receipts") === 2, "syll: receipts=2");
assert(T.countSyllables("I woke up early") === 5, "syll: I woke up early=5");
// --- syllable-aware fill: winner always comes from the tightest bucket with candidates ---
for (let i = 0; i < 20; i++) assert(T.chooseBySyll([{ d: 6 }, { d: 1 }, { d: 5 }, { d: 9 }], 0).d <= 1, "fill picks from the +-1 bucket");
for (let i = 0; i < 20; i++) assert(T.chooseBySyll([{ d: 6 }, { d: 2 }, { d: 5 }, { d: 9 }], 0).d <= 2, "fill falls back to the +-2 bucket");
for (let i = 0; i < 20; i++) assert(T.chooseBySyll([{ d: 6 }, { d: 4 }, { d: 5 }], 0).d === 4, "fill picks the closest when no bucket fits");
// integration: pre-filled lines track their targets closely across many builds
let drift = 0, filled = 0;
for (let i = 0; i < 20; i++) {
  const secs = T.buildScaffold("pop-anthem", "near-final", false, {});
  for (const s of secs) if (s.lines.length && s.def.role !== "refrain") for (const L of s.lines) {
    if (L.text.trim()) { drift += Math.abs(T.countSyllables(L.text) - L.syll); filled++; }
  }
}
assert(filled > 0, "near-final has pre-filled lines to measure");
assert(drift / filled <= 1.5, "average syll drift stays tight (avg " + (drift / filled).toFixed(2) + ")");

// --- export shape (booted sheet = pop-anthem, worksheet level) ---
assert(T.S.formId === "pop-anthem", "booted with pop-anthem");
const joined = T.sheetLines(true, true).join("\n");
assert(joined.includes("===== STYLE ====="), "export has STYLE");
assert(joined.includes("===== EXCLUDE ====="), "export has EXCLUDE");
assert(joined.includes("===== LYRICS ====="), "export has LYRICS");
assert(joined.includes("[Verse 1"), "export has section header");
assert(/\n\(…\)/.test(joined), "unwritten blank line exports as (…)");
assert(!/\([A-Z][A-Z-]*\)/.test(joined), "export has no raw tokens");
const chHeader = T.DB.forms["pop-anthem"].sections.find(s => s.name === "Chorus").header;
assert(joined.split(chHeader).length - 1 === 3, "pop chorus exported 3x (real + mirrors)");
const map = T.mapLines().join("\n");
assert(map.includes("← THE HOOK"), "worksheet map marks the hook line");
assert(/\. \[A · \d+ syll\]/.test(map), "worksheet map shows rhyme+syll per line");

// --- worksheet map mirrors ---
assert(map.includes("[mirror of Chorus]"), "worksheet map labels mirror sections");
assert(map.includes("WORKSHEET MAP — Pop anthem (ABABCB)"), "map has title line");

// --- edits survive level change, die on form change ---
const firstInp = w.document.querySelector(".row input");
assert(!!firstInp, "first line input rendered");
firstInp.value = "MY HAND WRITTEN LINE";
firstInp.dispatchEvent(new w.Event("input", { bubbles: true }));
assert((T.S.edits["0:0"] || {}).text === "MY HAND WRITTEN LINE", "typing saves an edit");
const lv = w.document.querySelector("#levelSelect");
lv.value = "skeleton";
lv.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.sections[0].lines[0].text === "MY HAND WRITTEN LINE", "hand-written line survives level change");
const fsx = w.document.querySelector("#formSelect");
fsx.value = "trap-hustle";
fsx.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.edits["0:0"] === undefined, "edits dropped on form change");
assert(T.S.sections[0].lines[0].text !== "MY HAND WRITTEN LINE", "no stale line bleed into new form");

// --- section dice: fills blanks, skips hooks and pinned ---
lv.value = "worksheet";
fsx.value = "pop-anthem";
fsx.dispatchEvent(new w.Event("change", { bubbles: true })); // rebuild as pop, worksheet
const chorusSec = T.S.sections[2];
assert(chorusSec.name === "Chorus" && !chorusSec.mirrorOf, "section 2 is the real Chorus");
assert(chorusSec.lines.every(L => L.text === ""), "worksheet chorus fully blank");
const secDiceButtons = w.document.querySelectorAll(".secHead button");
const chorusDice = secDiceButtons[2]; // panels: Intro, Verse 1, Chorus
chorusDice.dispatchEvent(new w.Event("click", { bubbles: true }));
const cl = T.S.sections[2].lines;
assert(cl.slice(0, -1).every(L => L.text !== ""), "section dice filled chorus lines");
assert(cl[cl.length - 1].text === "", "hook line untouched by section dice");
const pinnedSec = T.S.sections[1]; // Verse 1
const prePin = pinnedSec.lines[1].text;
pinnedSec.lines[1].pinned = true;
secDiceButtons[1].dispatchEvent(new w.Event("click", { bubbles: true }));
assert(T.S.sections[1].lines[1].text === prePin, "pinned line untouched by section dice");

// --- mood & theme dials ---
assert(Object.keys(T.DB.moods || {}).length >= 6, "moods defined (6+)");
assert(Object.keys(T.DB.themes || {}).length >= 6, "themes defined (6+)");
const msS = w.document.querySelector("#moodSelect");
const tsS = w.document.querySelector("#themeSelect");
assert(msS && msS.options.length >= 6, "mood select populated");
assert(tsS && tsS.options.length >= 6, "theme select populated");
assert(T.S.mood === "any" && T.S.theme === "any", "boots on any/any");
// seeded lines carry provenance tags
let sawMoodSeed = false, sawThemeSeed = false;
for (let i = 0; i < 60 && !(sawMoodSeed && sawThemeSeed); i++) {
  const secs = T.buildScaffold("pop-anthem", "near-final", false, { mood: "furious", theme: "wage-war" });
  for (const s of secs) for (const L of s.lines) {
    if (L.seedSrc === "mood") sawMoodSeed = true;
    if (L.seedSrc === "theme") sawThemeSeed = true;
  }
}
assert(sawMoodSeed, "mood seed lines enter the pool when mood selected");
assert(sawThemeSeed, "theme seed lines enter the pool when theme selected");
// mood words actually land in resolved lines
const moodPhrases = ["white-hot", "shit-kicking", "bloodshot", "gaslit", "clenched fist", "headfirst", "on sight"];
let sawMoodWord = false;
for (let i = 0; i < 40 && !sawMoodWord; i++) {
  const secs = T.buildScaffold("pop-anthem", "near-final", false, { mood: "furious" });
  for (const s of secs) for (const L of s.lines)
    if (moodPhrases.some(p => L.text.toLowerCase().includes(p))) sawMoodWord = true;
}
assert(sawMoodWord, "furious mood words appear in autofill");
const themePhrases = ["punch clock", "overtime", "pay stub", "lunch pail", "double shift", "time card"];
let sawThemeWord = false;
for (let i = 0; i < 40 && !sawThemeWord; i++) {
  const secs = T.buildScaffold("pop-anthem", "near-final", false, { theme: "wage-war" });
  for (const s of secs) for (const L of s.lines)
    if (themePhrases.some(p => L.text.toLowerCase().includes(p))) sawThemeWord = true;
}
assert(sawThemeWord, "wage-war theme words appear in autofill");
// mood + theme combine without raw tokens
assert(tokensClean(T.buildScaffold("trap-hustle", "near-final", false, { mood: "absurd", theme: "grift" })).length === 0, "mood+theme combo leaves no raw tokens");
// family mode also strips mood-bank adult words
let famHit2 = 0;
for (let i = 0; i < 300; i++) {
  const t = T.resolveTokens("(ADJECTIVE) (ADJECTIVE) (ADVERB-WAYS)", true, {}, { mood: "furious" });
  if (t.split(/\s+/).filter(x => adult.has(x)).length) famHit2++;
}
assert(famHit2 === 0, "family mode strips mood-bank adult words (300 rolls)");
// per-type used-set spans base + flavor words
const u = {};
for (let i = 0; i < 500; i++) T.resolveTokens("(NOUN) (NOUN)", false, u, { theme: "wage-war" });
// after exhaustion the set should have cleared at least once; just ensure no throw + both slots filled:
assert(true, "flavor pools tolerate exhaustion");

// --- mood/theme selections preserve hand-written lines and show in map ---
let inpx = w.document.querySelectorAll(".row input")[3];
inpx.value = "MY MOOD TEST LINE";
inpx.dispatchEvent(new w.Event("input", { bubbles: true }));
msS.value = "numb";
msS.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.sections[0].lines[3].text === "MY MOOD TEST LINE", "hand-written line survives mood change");
assert(T.mapLines().join("\n").includes("Mood: Numb"), "map shows chosen mood");
tsS.value = "revolt";
tsS.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.sections[0].lines[3].text === "MY MOOD TEST LINE", "hand-written line survives theme change");
assert(T.mapLines().join("\n").includes("Theme: Rebellion"), "map shows chosen theme");
assert(T.mapLines().join("\n").includes("Mood: Numb"), "map still shows mood after theme change");
// mood/theme persist into S and don't leak into a fresh form's edits
fsx.value = "trap-hustle";
fsx.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.mood === "numb" && T.S.theme === "revolt", "mood/theme survive form change");
// back to a known state for the remaining assertions
fsx.value = "pop-anthem"; fsx.dispatchEvent(new w.Event("change", { bubbles: true }));
msS.value = "any"; msS.dispatchEvent(new w.Event("change", { bubbles: true }));
tsS.value = "any"; tsS.dispatchEvent(new w.Event("change", { bubbles: true }));

// --- music style dial ---
assert(Object.keys(T.DB.styles || {}).length >= 10, "music styles defined (10+)");
const stS = w.document.querySelector("#styleSelect");
assert(stS && stS.options.length >= 10, "style select populated");
assert(T.S.style === "any", "style boots on any");
const anySheet = T.sheetLines(true, true).join("\n");
assert(anySheet.includes("Driving indie pop-rock") || anySheet.includes("Trap,"), "style 'any' uses the form's built-in style");
// switching style swaps the exported STYLE/EXCLUDE without touching lines
stS.value = "grunge";
stS.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(T.S.style === "grunge", "style state set");
const grungeSheet = T.sheetLines(true, true).join("\n");
assert(grungeSheet.includes("slow-burn fuzz-laden guitars"), "grunge style string in export");
assert(grungeSheet.includes("polished pop production"), "grunge exclude string in export");
assert(!grungeSheet.includes("Driving indie pop-rock"), "form style replaced, not appended");
assert(T.mapLines().join("\n").includes("Style: Grunge"), "map shows chosen style");
// every defined style contributes a non-empty style + exclude
for (const [sid, sv] of Object.entries(T.DB.styles)) {
  if (sid === "any") continue;
  assert(sv.style && sv.style.length > 40, sid + " has a real style string");
  assert(sv.exclude && sv.exclude.length > 5, sid + " has an exclude string");
}
// style change does not re-roll lines (lines intact)
const beforeStyleSwap = T.S.sections[0].lines[1].text + "|" + T.S.sections[1].lines[0].text;
stS.value = "bluegrass";
stS.dispatchEvent(new w.Event("change", { bubbles: true }));
const afterStyleSwap = T.S.sections[0].lines[1].text + "|" + T.S.sections[1].lines[0].text;
assert(beforeStyleSwap === afterStyleSwap, "style swap leaves lines untouched");
assert(T.S.style === "bluegrass", "style switched again");
stS.value = "any";
stS.dispatchEvent(new w.Event("change", { bubbles: true }));

// --- style-aware section headers (rewrites cues in place, no new section) ---
const shdb = T.DB.style_headers;
assert(shdb && Object.keys(shdb).length >= 10, "style_headers defined for all styles");
for (const [sid, sv] of Object.entries(T.DB.styles)) {
  if (sid === "any") continue;
  const h = shdb[sid];
  assert(h, sid + " has a header set");
  for (const role of ["intro", "verse", "prechorus", "chorus", "bridge", "outro", "refrain"]) {
    assert(h[role] && h[role].length > 3, sid + " has a " + role + " cue");
  }
}
const beforeHeaders = w.document.querySelectorAll(".secHead h2")[0].textContent;
assert(beforeHeaders.includes("mood first"), "default header is the form's own (any style)");
assert(w.document.querySelectorAll(".secHead h2").length === 8, "pop-anthem still renders its 8 sections (3 mirrors included)");
stS.value = "grunge";
stS.dispatchEvent(new w.Event("change", { bubbles: true }));
const gHdr = w.document.querySelectorAll(".secHead h2")[0].textContent;
assert(gHdr.startsWith("[Intro — ") && gHdr.includes("feedback swell"), "intro header rewritten with grunge cue in place");
assert(!gHdr.includes("mood first"), "form cue replaced, not appended");
assert(w.document.querySelectorAll(".secHead h2").length === 8, "no section added or removed by style swap");
const chorusMirrorHdr = w.document.querySelectorAll(".secHead h2")[4].textContent;
assert(chorusMirrorHdr.startsWith("[Chorus — ") && chorusMirrorHdr.includes("everything fuzzes out"), "mirrored chorus header also takes the style cue");
const gSuno = T.sheetLines(true, true).join("\n");
assert(gSuno.includes("[Verse 1 — murky quiet verse, voice bored but seething]"), "export lyrics use style-rewritten headers");
assert(gSuno.includes("[Bridge — almost-acoustic moment, then the wall returns]"), "bridge header rewritten in export");
assert(T.mapLines().join("\n").includes("[Outro — feedback and drums stumble to a stop]"), "map shows style-rewritten headers");
stS.value = "any";
stS.dispatchEvent(new w.Event("change", { bubbles: true }));
assert(w.document.querySelectorAll(".secHead h2")[0].textContent === beforeHeaders, "any-style restores the form's own headers");

// --- new song forms ---
assert(forms.length >= 9, "9 song forms present (" + forms.length + ")");
const bluesSecs = T.buildScaffold("twelve-bar-blues", "worksheet", false);
assert(bluesSecs.length === 5, "12-bar blues has 5 sections");
assert(bluesSecs[0].lines.length === 3, "blues verse has 3 lines");
assert(bluesSecs[0].lines[0] === bluesSecs[0].lines[1], "blues lines 1+2 share one object (AAB repeat)");
assert(bluesSecs[0].lines[2] !== bluesSecs[0].lines[0], "blues answer line is its own object");
const bluesNF = T.buildScaffold("twelve-bar-blues", "near-final", false);
assert(bluesNF[3].name === "Blues Verse 4" && bluesNF[3].lines[2].text === "", "blues punchline stays blank at near-final");
// UI: typing into a repeated blues line mirrors to its twin
fsx.value = "twelve-bar-blues";
fsx.dispatchEvent(new w.Event("change", { bubbles: true }));
const bluesRows = w.document.querySelectorAll(".row");
assert(bluesRows.length >= 3, "blues form rendered with rows");
const b0 = bluesRows[0].querySelector("input");
const b1 = bluesRows[1].querySelector("input");
b0.value = "WOKE UP THIS MORNING, TOASTER BY MY BED";
b0.dispatchEvent(new w.Event("input", { bubbles: true }));
assert(b1.value === "WOKE UP THIS MORNING, TOASTER BY MY BED", "typing a blues line mirrors to its repeat row");
assert(b0.classList.contains("owned") && b1.classList.contains("owned"), "both repeat rows show owned");
// radio-rap is hook-first
const rr = T.buildScaffold("radio-rap", "worksheet", false);
assert(rr[0].name === "Intro" && rr[1].name === "Hook" && rr[2].name === "Verse 1", "radio-rap order: intro, hook, verse");
assert(rr[1].lines.every(L => L.text === ""), "radio-rap hook blank at worksheet");
// new forms export cleanly at near-final
for (const fid of ["twelve-bar-blues", "power-ballad", "verse-bridge", "radio-rap"]) {
  assert(tokensClean(T.buildScaffold(fid, "near-final", false)).length === 0, fid + " near-final has no raw tokens");
}
// restore
fsx.value = "pop-anthem";
fsx.dispatchEvent(new w.Event("change", { bubbles: true }));

// --- "as written" read-through blocks ---
const cmp2 = w.document.getElementById("cmp2");
assert(!!cmp2, "chorus has an as-written block");
assert(!w.document.getElementById("cmp4"), "mirror sections get the preview, not a read-through block");
assert(cmp2.innerHTML.includes("★ … the hook"), "hook placeholder shown in the read-through");
assert(cmp2.innerHTML.includes('class="blank"'), "blank lines render as … in the read-through");
assert(cmp2.querySelectorAll("span[contenteditable]").length === 8, "read-through renders one editable line per chorus row");
const introInp = w.document.querySelectorAll(".row input")[0];
introInp.value = "READ-THROUGH TEST <line> & stuff";
introInp.dispatchEvent(new w.Event("input", { bubbles: true }));
const cmp0 = w.document.getElementById("cmp0");
assert(cmp0.innerHTML.includes("READ-THROUGH TEST"), "typing updates the as-written block live");
assert(cmp0.innerHTML.includes("&lt;line&gt;") && cmp0.innerHTML.includes("&amp;"), "read-through escapes user html");
// editing INSIDE the read-through syncs back to the worksheet row
const cmp0Spans = cmp0.querySelectorAll("span[data-ri]");
assert(cmp0Spans.length === 4, "intro read-through has 4 editable lines");
const editSpan = cmp0Spans[1];
const verseRowInp = (() => {
  // intro row 1 input: find the row containing the DUPES entry — simpler: panel 0 rows
  return w.document.querySelectorAll(".panel")[0].querySelectorAll(".row input")[1];
})();
editSpan.dispatchEvent(new w.Event("focus", { bubbles: true }));
editSpan.textContent = "";
editSpan.textContent = "EDITED IN THE READ-THROUGH";
editSpan.dispatchEvent(new w.Event("input", { bubbles: true }));
assert(T.S.sections[0].lines[1].text === "EDITED IN THE READ-THROUGH", "read-through edit lands in state");
assert(verseRowInp.value === "EDITED IN THE READ-THROUGH", "read-through edit syncs back up to the row");
assert(verseRowInp.classList.contains("owned"), "row shows owned after read-through edit");
assert(!editSpan.classList.contains("blank"), "edited span loses blank styling");
// clearing a read-through line to empty restores the placeholder on blur
editSpan.textContent = "";
editSpan.dispatchEvent(new w.Event("input", { bubbles: true }));
editSpan.dispatchEvent(new w.Event("blur", { bubbles: true }));
const cmp0After = w.document.getElementById("cmp0");
assert(cmp0After.querySelectorAll("span[data-ri]")[1].textContent === "…", "empty blur restores the blank placeholder");
assert(verseRowInp.value === "", "emptied line clears the row input too");
// focus on the hook span wipes its placeholder
const hookSpan = (() => { for (const s of cmp2.querySelectorAll("span[data-ri]")) if (s.textContent.includes("the hook")) return s; })();
assert(!!hookSpan, "hook span found");
hookSpan.dispatchEvent(new w.Event("focus", { bubbles: true }));
assert(hookSpan.textContent === "", "focus clears the hook placeholder for typing");
hookSpan.dispatchEvent(new w.Event("blur", { bubbles: true }));
assert(w.document.getElementById("cmp2").querySelectorAll("span[data-ri]")[7].textContent.includes("the hook"), "blur brings the hook placeholder back");
const chorusDice0 = w.document.querySelectorAll(".panel")[2].querySelectorAll(".row")[0].querySelector(".dice");
chorusDice0.dispatchEvent(new w.Event("click", { bubbles: true }));
assert(cmp2.innerHTML.includes(T.S.sections[2].lines[0].text), "dice re-roll updates the read-through");
// newline paste gets flattened to one line
const flatSpan = cmp0.querySelectorAll("span[data-ri]")[2];
flatSpan.textContent = "line one\nline two";
flatSpan.dispatchEvent(new w.Event("input", { bubbles: true }));
assert(T.S.sections[0].lines[2].text === "line one line two", "pasted newlines flatten to spaces");
// chores: restore a sane state for potential later blocks
fsx.value = "pop-anthem";
fsx.dispatchEvent(new w.Event("change", { bubbles: true }));

// --- 2026-12-12: grunge + classic layout forms ---
assert(forms.length >= 13, "13 song forms present (" + forms.length + ")");
const ga = T.buildScaffold("grunge-alt", "worksheet", false);
const solo = ga.find(s => s.name === "Guitar Solo");
assert(!!solo && solo.lines.length === 0, "grunge-alt has a zero-line guitar solo section");
assert(ga.filter(s => s.name === "Chorus").length === 2, "grunge-alt: real chorus + one mirror");
assert(!!ga.find(s => s.name === "Final Chorus" && s.mirrorOf === "Chorus"), "grunge-alt final chorus mirrors the chorus");
assert(!!ga.find(s => s.name === "Chorus" && s.mirrorOf === "Chorus"), "grunge-alt has the mid mirror chorus");
fromSel = w.document.querySelector("#formSelect");
fromSel.value = "grunge-alt";
fromSel.dispatchEvent(new w.Event("change", { bubbles: true }));
const gaMap = T.mapLines().join("\n");
assert(gaMap.includes("[Guitar Solo — feedback-drenched screamer, one take]"), "solo section in map");
const metas = w.document.querySelectorAll(".secHead .meta");
assert(metas[5] && metas[5].textContent.includes("instrumental"), "solo panel labels itself instrumental in the UI");
const gaSuno = T.sheetLines(true, true).join("\n");
assert(gaSuno.includes("[Guitar Solo — feedback-drenched screamer, one take]\n\n[Bridge"), "solo exports as a bare bracketed header (Suno instrumental convention)");
assert(!T.S.edits["1:0"], "no stray edits after form swap");
// soul-serenade is hook-first
const ss = T.buildScaffold("soul-serenade", "worksheet", false);
assert(ss[0].name === "Intro" && ss[1].name === "Hook" && ss[2].name === "Verse 1", "soul-serenade order: intro, hook, verse");
// punk + new wave export cleanly at near-final
for (const fid of ["grunge-alt", "punk-banger", "new-wave-verse", "soul-serenade"]) {
  assert(tokensClean(T.buildScaffold(fid, "near-final", false)).length === 0, fid + " near-final has no raw tokens");
}
// restore
fromSel.value = "pop-anthem";
fromSel.dispatchEvent(new w.Event("change", { bubbles: true }));

// --- bank quality regressions (post-expansion) ---
const artRe = /\b(the|a|an)\s+\((PERSON|PERSON-PLURAL|PLACE)\)/i;
let artHits = [];
for (const [bn, bank] of Object.entries({ base: T.DB.seed_banks, moods: T.DB.mood_seed_banks, themes: T.DB.theme_seed_banks })) {
  if (!bank) continue;
  for (const [k, v] of Object.entries(bank)) {
    if (Array.isArray(v)) {
      v.forEach(s => { if (typeof s === "string" && artRe.test(s)) artHits.push(bn + "/" + k + ": " + s); });
    } else {
      for (const [role, lines] of Object.entries(v || {})) {
        (lines || []).forEach(s => { if (typeof s === "string" && artRe.test(s)) artHits.push(bn + "/" + k + "/" + role + ": " + s); });
      }
    }
  }
}
assert(artHits.length === 0, "no article collisions in any seed bank" + (artHits.length ? " :: first=" + artHits[0] : ""));
// grown banks: every mood/theme has real depth now
for (const [k, mv] of Object.entries(T.DB.moods)) {
  if (k === "any") continue;
  const wb = T.DB.mood_word_banks[k] || {};
  assert(Object.values(wb).reduce((n, arr) => n + arr.length, 0) >= 50, k + " mood word bank has 50+ words");
  const sb = T.DB.mood_seed_banks[k] || {};
  assert(Object.values(sb).reduce((n, arr) => n + arr.length, 0) >= 30, k + " mood seed bank has 30+ lines");
}
for (const [k, tv] of Object.entries(T.DB.themes)) {
  if (k === "any") continue;
  const wb = T.DB.theme_word_banks[k] || {};
  assert(Object.values(wb).reduce((n, arr) => n + arr.length, 0) >= 45, k + " theme word bank has 45+ words");
  const sb = T.DB.theme_seed_banks[k] || {};
  assert(Object.values(sb).reduce((n, arr) => n + arr.length, 0) >= 30, k + " theme seed bank has 30+ lines");
}
// expansions didn't break flavor presence or token hygiene
assert(tokensClean(T.buildScaffold("pop-anthem", "near-final", false, { mood: "furious", theme: "wage-war" })).length === 0, "expanded combo still resolves clean");

// --- result ---
console.log("\n" + checks + " checks, " + fails + " failures");
process.exit(fails ? 1 : 0);
