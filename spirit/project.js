"use strict";

// Ordinary anchors expose every section without JavaScript. Enhancement keeps
// one reading view open and reveals deep-link targets before scrolling.
const reader = document.getElementById("research");
const topicTabs = document.querySelector(".project-topic-tabs");
const topics = Array.from(topicTabs?.querySelectorAll("a") || [])
  .map(tab => ({ tab, panel: document.getElementById(tab.hash.slice(1)) }))
  .filter(item => item.panel);
const resultsStart = document.getElementById("results-figure-details");
let resolvingHash = false;
document.querySelectorAll(".supporting-evidence").forEach(detail => { detail.open = false; });

function selectTopic(topic) {
  for (const item of topics) {
    const selected = item === topic;
    item.panel.hidden = !selected;
    item.tab.setAttribute("aria-selected", String(selected));
    item.tab.tabIndex = selected ? 0 : -1;
  }
}
function setFragment(hash, replace = false) {
  if (location.hash !== hash) history[replace ? "replaceState" : "pushState"](history.state, "", hash);
}
function revealProjectTarget() {
  let target;
  try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); }
  catch { return; }
  if (!target) {
    if (!location.hash && topics.length) selectTopic(topics[0]);
    return;
  }
  const topic = topics.find(item => item.panel === target || item.panel.contains(target));
  if (topic) selectTopic(topic);
  if (target.id === "main" && topics.length) selectTopic(topics[0]);
  const experiment = target.closest(".experiment-panel")
    || (target.id === "spirit-experiments" ? document.getElementById("experiment-models") : null);
  resolvingHash = true;
  if (experiment) {
    const tab = document.querySelector('.experiment-tabs a[href="#' + experiment.id + '"]');
    if (tab?.getAttribute("aria-selected") !== "true") tab?.click();
  }
  // Parent topic and experiment URLs restore their default view, including on Back.
  const parentView = target === experiment || (target === topic?.panel && !experiment);
  const chartView = target.closest("[data-chart-view]")
    || (parentView ? target.querySelector("[data-chart-view]") : null);
  if (chartView?.hidden) {
    chartView.closest("[data-chart-views]")?.querySelector('[aria-controls="' + chartView.id + '"]')?.click();
  }
  resolvingHash = false;
  if (target.id === "citation") document.getElementById("citation-bibtex").open = true;
  for (let detail = target.closest("details"); detail; detail = detail.parentElement?.closest("details")) {
    detail.open = true;
  }
  let scrollTarget = target;
  if (target === topic?.panel) scrollTarget = target.firstElementChild || target;
  else if (target === experiment) scrollTarget = resultsStart;
  else if (target === chartView) {
    // Keep the view selector in sight. NF4 range links also include the plot legend.
    scrollTarget = target.closest(".result-plot")
      || target.closest("[data-chart-views]")?.querySelector(".chart-view-controls")
      || target;
  }
  requestAnimationFrame(() => {
    // For adaptation links, keep as much context as fits above the complete chart.
    if (scrollTarget.matches(".adaptation-view-controls")) {
      const inset = parseFloat(getComputedStyle(scrollTarget).scrollMarginTop);
      const bottom = target.getBoundingClientRect().bottom;
      for (const start of [topic.panel.firstElementChild, resultsStart, experiment]) {
        const top = start.getBoundingClientRect().top;
        if (bottom - top + inset <= window.innerHeight) {
          window.scrollBy({ top: top - inset, behavior: "instant" });
          return;
        }
      }
    }
    // Include the stacked summary when the entire chart still fits below the navigation.
    if (scrollTarget.matches(".stream-evidence .result-plot")) {
      const card = scrollTarget.closest(".stream-evidence");
      const summary = card.querySelector(".result-finding");
      const stacked = summary.getBoundingClientRect().bottom <= scrollTarget.getBoundingClientRect().top;
      const inset = parseFloat(getComputedStyle(card).scrollMarginTop);
      const height = target.getBoundingClientRect().bottom - card.getBoundingClientRect().top;
      if (stacked && height + inset <= window.innerHeight) scrollTarget = card;
    }
    scrollTarget.scrollIntoView({ block: "start", behavior: "instant" });
  });
}
if (topicTabs && topics.length) {
  topicTabs.setAttribute("role", "tablist");
  for (const [index, topic] of topics.entries()) {
    topic.tab.setAttribute("role", "tab");
    topic.tab.setAttribute("aria-controls", topic.panel.id);
    topic.panel.setAttribute("role", "tabpanel");
    topic.panel.setAttribute("aria-labelledby", topic.tab.id);
    topic.tab.addEventListener("click", event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setFragment(topic.tab.hash);
      revealProjectTarget();
    });
    topic.tab.addEventListener("keydown", event => {
      let next;
      if (event.key === "ArrowRight") next = (index + 1) % topics.length;
      else if (event.key === "ArrowLeft") next = (index + topics.length - 1) % topics.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = topics.length - 1;
      else if (event.key === " ") next = index;
      else return;
      event.preventDefault();
      setFragment(topics[next].tab.hash, true);
      revealProjectTarget();
      topics[next].tab.focus({ preventScroll: true });
    });
  }
  selectTopic(topics[0]);
}
window.addEventListener("hashchange", revealProjectTarget);
window.addEventListener("pageshow", revealProjectTarget);
if (location.hash) revealProjectTarget();

// research.js owns selection. Record the visible study when revisiting an experiment.
function recordExperiment(tab, replace = false) {
  const panel = document.getElementById(tab.getAttribute("aria-controls"));
  const selected = panel.querySelector('[data-chart-select][aria-pressed="true"]');
  const first = panel.querySelector("[data-chart-select]");
  const hash = selected && selected !== first ? "#" + selected.getAttribute("aria-controls") : tab.hash;
  setFragment(hash, replace);
  resultsStart.scrollIntoView({ block: "start", behavior: "instant" });
}
reader?.addEventListener("click", event => {
  const button = event.target.closest("button[data-chart-select]");
  if (button && !resolvingHash) setFragment("#" + button.getAttribute("aria-controls"));
});
document.querySelector(".experiment-tabs")?.addEventListener("click", event => {
  const tab = event.target.closest("a[role='tab']");
  if (!tab || resolvingHash || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  recordExperiment(tab);
});
document.querySelector(".experiment-tabs")?.addEventListener("keydown", event => {
  if (!["ArrowRight", "ArrowLeft", "Home", "End", " "].includes(event.key)) return;
  const tab = event.currentTarget.querySelector('[aria-selected="true"]');
  if (tab) recordExperiment(tab, true);
});

const citation = document.getElementById("citation");
const bibtex = document.getElementById("citation-bibtex");
function revealCitation() {
  if (!bibtex.open) return;
  const { top, bottom } = citation.getBoundingClientRect();
  const navBottom = document.querySelector(".project-navigation").getBoundingClientRect().bottom;
  // On short screens keep the heading and actions below the sticky navigation.
  const distance = Math.min(bottom - window.innerHeight, top - navBottom - 12);
  if (distance > 0) window.scrollBy({ top: distance, behavior: "instant" });
}
bibtex.querySelector("summary").addEventListener("click", () => {
  if (!bibtex.open) requestAnimationFrame(revealCitation);
});

const copyCitation = document.getElementById("copy-citation");
const citationStatus = document.getElementById("citation-status");
if (copyCitation && navigator.clipboard && window.isSecureContext) {
  copyCitation.hidden = false;
  const copyLabel = copyCitation.textContent;
  let resetTimer;
  function resetCopy() {
    clearTimeout(resetTimer);
    copyCitation.textContent = copyLabel;
    copyCitation.style.minWidth = "";
    citationStatus.textContent = "";
    citationStatus.classList.add("sr-only");
  }
  bibtex.addEventListener("toggle", () => {
    if (!bibtex.open) resetCopy();
  });
  copyCitation.addEventListener("click", async () => {
    resetCopy();
    try {
      await navigator.clipboard.writeText(document.getElementById("citation-text").textContent);
      if (!bibtex.open) return;
      copyCitation.style.minWidth = copyCitation.getBoundingClientRect().width + "px";
      copyCitation.textContent = "Copied";
      citationStatus.textContent = "BibTeX copied.";
      resetTimer = setTimeout(resetCopy, 1850);
    } catch {
      citationStatus.classList.remove("sr-only");
      citationStatus.textContent = "Select the text below or download the BibTeX file.";
      revealCitation();
    }
  });
}

// Print the complete article, then restore disclosure preferences.
const printDetails = Array.from(document.querySelectorAll(".citation-bibtex, .supporting-evidence, .method-page .method-detail"));
let detailsBeforePrint = null;
window.addEventListener("beforeprint", () => {
  if (detailsBeforePrint !== null) return;
  detailsBeforePrint = printDetails.map(detail => [detail, detail.open]);
  printDetails.forEach(detail => { detail.open = true; });
});
window.addEventListener("afterprint", () => {
  detailsBeforePrint?.forEach(([detail, open]) => { detail.open = open; });
  detailsBeforePrint = null;
});
