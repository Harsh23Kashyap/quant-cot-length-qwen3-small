import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Run { cot_tokens: number; closed: boolean; pred: string | null; correct: boolean; head: string; tail: string }
interface Case { idx: number; gold: string; bf16: Run; rtn4: Run }

const PREFS_KEY = "study-023-prefs";
const EXAMPLE_IDX = 10;
const EXPORT_CLAIMS = ["C1", "C3", "C6", "C13", "C14"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let cases: Case[] = [];
let cap = 4096;
let selected = EXAMPLE_IDX;
let compareIdx: number | null = null;
let data: StudyData;
let wired = false;

const fmt = (n: number) => n.toLocaleString("en-US");
const kind = (c: Case) => (c.rtn4.cot_tokens > c.bf16.cot_tokens ? "longer" : c.rtn4.cot_tokens < c.bf16.cot_tokens ? "shorter" : "tie");
const byIdx = (i: number) => cases.find((c) => c.idx === i)!;

function el(tag: string, attrs: Record<string, string> = {}, text?: string): HTMLElement {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function runNote(r: Run): string {
  const end = r.closed ? "closed" : "hit the cap";
  return `${fmt(r.cot_tokens)} tokens, ${end}, answer ${r.pred ?? "none"} (${r.correct ? "correct" : "wrong"})`;
}

function tapes(c: Case, fraction = 1): HTMLElement {
  const wrap = el("div", { class: "tapes" });
  for (const [cfg, name] of [["bf16", "BF16"], ["rtn4", "RTN-INT4"]] as const) {
    const r = c[cfg];
    const row = el("div", { class: "tape-row" });
    const label = el("div", { class: "tape-label" });
    label.append(el("span", {}, name), el("span", { class: "num" }, runNote(r)));
    const tape = el("div", { class: `tape ${cfg === "bf16" ? "bf" : "rt"}`, role: "img", "aria-label": `${name}: ${runNote(r)}, out of a ${fmt(cap)}-token cap` });
    const bar = el("span");
    bar.style.width = `${(100 * r.cot_tokens) / cap}%`;
    bar.style.transform = `scaleX(${fraction})`;
    tape.append(bar);
    row.append(label, tape);
    wrap.append(row);
  }
  const scale = el("div", { class: "scale", "aria-hidden": "true" });
  scale.append(el("span", {}, "0"), el("span", {}, `cap ${fmt(cap)}`));
  wrap.append(scale);
  return wrap;
}

function sheet(target: HTMLElement, c: Case, title: string): void {
  target.replaceChildren();
  target.append(el("h3", {}, title));
  target.append(tapes(c));
  const dl = el("dl", { class: "pair-list" });
  const diff = c.rtn4.cot_tokens - c.bf16.cot_tokens;
  const pairs: [string, string][] = [
    ["Gold answer", c.gold],
    ["Length change", diff === 0 ? "tie (both at the cap)" : `${diff > 0 ? "+" : ""}${fmt(diff)} tokens under RTN-INT4`],
    ["Counted in the sign test", kind(c) === "tie" ? "no, tied" : "yes"],
  ];
  for (const [k, v] of pairs) dl.append(el("dt", {}, k), el("dd", {}, v));
  target.append(dl);
  const ex = el("div", { class: "excerpts" });
  for (const [cfg, name] of [["bf16", "BF16"], ["rtn4", "RTN-INT4"]] as const) {
    const box = el("div");
    box.append(el("h4", {}, `${name}, opening`), el("blockquote", { class: cfg === "rtn4" ? "rt" : "" }, c[cfg].head));
    box.append(el("h4", {}, `${name}, ${c[cfg].closed ? "closing" : "last lines before the cap"}`), el("blockquote", { class: cfg === "rtn4" ? "rt" : "" }, c[cfg].tail));
    ex.append(box);
  }
  target.append(ex);
}

function visibleCases(): Case[] {
  const filter = $<HTMLSelectElement>("#filter").value;
  return cases.filter((problem) => filter === "all" || kind(problem) === filter);
}

function renderList(): void {
  const list = $("#case-list");
  const previousScroll = list.scrollTop;
  list.replaceChildren();
  list.removeAttribute("aria-activedescendant");
  for (const problem of visibleCases()) {
    const active = problem.idx === selected;
    const id = `problem-${problem.idx}`;
    const li = el("li", { id, role: "option", "aria-selected": String(active), "data-idx": String(problem.idx) });
    li.append(el("span", {}, `Row ${problem.idx}`), el("span", { class: "num muted" }, `${fmt(problem.bf16.cot_tokens)} / ${fmt(problem.rtn4.cot_tokens)}`));
    li.addEventListener("click", () => select(problem.idx));
    list.append(li);
    if (active) list.setAttribute("aria-activedescendant", id);
  }
  list.scrollTop = previousScroll;
  const active = list.querySelector('[aria-selected="true"]');
  if (active) {
    const option = active.getBoundingClientRect();
    const viewport = list.getBoundingClientRect();
    if (option.top < viewport.top) list.scrollTop += option.top - viewport.top;
    else if (option.bottom > viewport.bottom) list.scrollTop += option.bottom - viewport.bottom;
  }
}

function renderCompare(): void {
  const sel = $<HTMLSelectElement>("#compare");
  sel.replaceChildren(el("option", { value: "" }, "No second problem"));
  for (const c of cases) if (c.idx !== selected) sel.append(el("option", { value: String(c.idx) }, `Row ${c.idx}`));
  sel.value = compareIdx !== null && compareIdx !== selected ? String(compareIdx) : "";
  const box = $("#compare-sheet");
  if (sel.value) sheet(box, byIdx(Number(sel.value)), `Compared with GSM8K test row ${sel.value}`);
  else box.replaceChildren();
}

function select(i: number): void {
  selected = i;
  if (compareIdx === i) compareIdx = null;
  sheet($("#sheet"), byIdx(i), `GSM8K test row ${i}`);
  renderList();
  renderCompare();
  drawScatter();
  playback.jump(STEPS - 1);
}

function drawScatter(): void {
  const size = 320, pad = 44, span = size - pad - 12;
  const x = (v: number) => pad + (span * v) / cap;
  const y = (v: number) => size - pad - (span * v) / cap;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${size} ${size}`);
  svg.setAttribute("role", "img");
  const longer = cases.filter((c) => kind(c) === "longer").length;
  svg.setAttribute("aria-label", `Scatter of ${cases.length} problems, BF16 tokens across, RTN-INT4 tokens up; ${longer} sit above the diagonal`);
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.append(n);
    return n;
  };
  for (const t of [0, 1024, 2048, 3072, 4096]) {
    add("line", { class: "grid", x1: x(t), x2: x(t), y1: y(0), y2: y(cap) });
    add("line", { class: "grid", x1: x(0), x2: x(cap), y1: y(t), y2: y(t) });
  }
  add("line", { class: "diag", x1: x(0), y1: y(0), x2: x(cap), y2: y(cap) });
  add("text", { x: x(0), y: size - 24 }, "0");
  add("text", { x: x(cap), y: size - 24, "text-anchor": "end" }, fmt(cap));
  add("text", { x: pad + span / 2, y: size - 6, "text-anchor": "middle" }, "BF16 tokens");
  for (const c of cases) {
    const d = add("circle", { class: `dot${kind(c) === "longer" ? " up" : ""}${c.idx === selected ? " sel" : ""}`, cx: x(c.bf16.cot_tokens), cy: y(c.rtn4.cot_tokens), r: c.idx === selected ? 6 : 4 });
    const t = document.createElementNS(ns, "title");
    t.textContent = `Row ${c.idx}: BF16 ${fmt(c.bf16.cot_tokens)}, RTN-INT4 ${fmt(c.rtn4.cot_tokens)}`;
    d.append(t);
  }
  $("#scatter").replaceChildren(svg);
}

const STEPS = 12;
const playback = new Playback(STEPS, 120, (i) => {
  const frac = (i + 1) / STEPS;
  document.querySelectorAll<HTMLElement>("#sheet .tape span").forEach((s) => (s.style.transform = `scaleX(${frac})`));
}, (s) => { $("#playstate").textContent = s; });

function exportComparison(): void {
  const chosen = [selected, ...(compareIdx !== null ? [compareIdx] : [])].map(byIdx);
  const problems = chosen.map((c) => ({ idx: c.idx, gold: c.gold, bf16: strip(c.bf16), rtn4: strip(c.rtn4) }));
  downloadJson(`study-023-rows-${chosen.map((c) => c.idx).join("-")}.json`, { run: data.run, cap, problems }, data, EXPORT_CLAIMS);
}
const strip = (r: Run) => ({ cot_tokens: r.cot_tokens, closed: r.closed, pred: r.pred, correct: r.correct });

function wire(): void {
  if (wired) return;
  wired = true;
  const prefs = readPrefs(PREFS_KEY, { filter: "all" });
  const filter = $<HTMLSelectElement>("#filter");
  if (["all", "longer", "shorter", "tie"].includes(prefs.filter)) filter.value = prefs.filter;
  filter.addEventListener("change", () => {
    writePrefs(PREFS_KEY, { filter: filter.value });
    const visible = visibleCases();
    if (visible.some((problem) => problem.idx === selected) || !visible.length) renderList();
    else select(visible[0].idx);
  });
  $<HTMLSelectElement>("#compare").addEventListener("change", (e) => {
    const v = (e.target as HTMLSelectElement).value;
    compareIdx = v ? Number(v) : null;
    renderCompare();
  });
  $("#case-list").addEventListener("keydown", (event) => {
    const visible = visibleCases();
    const current = visible.findIndex((problem) => problem.idx === selected);
    let target;
    switch (event.key) {
      case "Home": target = visible[0]; break;
      case "End": target = visible[visible.length - 1]; break;
      case "ArrowDown": target = visible[Math.min(visible.length - 1, current + 1)]; break;
      case "ArrowUp": target = visible[Math.max(0, current - 1)]; break;
      default: return;
    }
    event.preventDefault();
    if (target) select(target.idx);
  });
  $("#open-example").addEventListener("click", () => {
    if (!visibleCases().some((problem) => problem.idx === EXAMPLE_IDX)) {
      filter.value = "all";
      writePrefs(PREFS_KEY, { filter: filter.value });
    }
    select(EXAMPLE_IDX);
    $("#bench-h").scrollIntoView();
    $("#case-list").focus();
  });
  $("#play").addEventListener("click", () => { playback.reset(); playback.play(); });
  $("#pause").addEventListener("click", () => playback.pause());
  $("#export").addEventListener("click", exportComparison);
  const syncMotion = () => { $("#play").hidden = reducedMotion.matches; $("#pause").hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
}

function render(d: StudyData): void {
  data = d;
  cases = d.cases as Case[];
  cap = d.cap as number;
  $("#lead-tapes").replaceChildren(tapes(byIdx(EXAMPLE_IDX)));
  wire();
  const visible = visibleCases();
  select(visible.find((problem) => problem.idx === selected)?.idx ?? visible[0]?.idx ?? selected);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    render(await loadData());
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
