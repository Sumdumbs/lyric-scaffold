// _scaffold_sample.js — print a demo worksheet + Suno sheet. Run: node _scaffold_sample.js [form] [level] [mood] [theme] [style]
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
const T = w.__scaffold_test;
const form = process.argv[2] || "pop-anthem";
const level = process.argv[3] || "worksheet";
const mood = process.argv[4] || "any";
const theme = process.argv[5] || "any";
const style = process.argv[6] || "any";
const setAndFire = (sel, val) => {
  const el = w.document.querySelector(sel);
  el.value = val;
  el.dispatchEvent(new w.Event("change", { bubbles: true }));
};
setAndFire("#formSelect", form);
setAndFire("#levelSelect", level);
setAndFire("#moodSelect", mood);
setAndFire("#themeSelect", theme);
setAndFire("#styleSelect", style);
console.log("\n########## WORKSHEET MAP (" + form + " / " + level + " / " + mood + " / " + theme + " / " + style + ") ##########\n");
console.log(T.mapLines().join("\n"));
console.log("\n########## SUNO SHEET ##########\n");
console.log(T.sheetLines(true, true).join("\n"));

