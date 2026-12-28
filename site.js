"use strict";

// The page, navigation, and paper summary work without JavaScript.
const copyButton = document.querySelector("#copy-email");
const copyStatus = document.querySelector("#copy-status");
const emailLink = document.querySelector(".contact-email");
if (copyButton && copyStatus && emailLink && navigator.clipboard && window.isSecureContext) {
  copyButton.hidden = false;
  copyButton.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(emailLink.getAttribute("href").replace(/^mailto:/, ""));
      copyStatus.textContent = "Email address copied.";
    } catch {
      copyStatus.textContent = "Please select and copy the address above.";
    }
  });
}

// A second close control keeps long research details easy to leave on mobile.
const researchDetails = document.querySelector(".paper-summary");
const detailsSummary = researchDetails?.querySelector("summary");
const closeDetails = researchDetails?.querySelector(".details-close");
if (detailsSummary && closeDetails) {
  closeDetails.hidden = false;
  closeDetails.addEventListener("click", () => {
    researchDetails.open = false;
    detailsSummary.focus({ preventScroll: true });
    detailsSummary.scrollIntoView({
      block: "start",
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth",
    });
  });
}

// Enhance the research links into mutually exclusive, keyboard-accessible tabs.
const researchTabs = document.querySelector(".research-tabs");
const researchViews = Array.from(researchTabs?.querySelectorAll("a") || [])
  .map((tab) => ({ tab, panel: document.getElementById(tab.hash.slice(1)) }))
  .filter(({ panel }) => panel);

if (researchTabs && researchViews.length) {
  researchTabs.setAttribute("role", "tablist");
  for (const { tab, panel } of researchViews) {
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panel.id);
    panel.setAttribute("role", "tabpanel");
    panel.setAttribute("aria-labelledby", tab.id);
    panel.tabIndex = 0;
  }

  // Shift+Tab can return focus from a chart far below the panel title.
  researchDetails.addEventListener("focusin", ({ target, relatedTarget }) => {
    if (!relatedTarget || !target.matches('[role="tabpanel"]:focus-visible')) return;
    const title = target.querySelector("h4, h5")?.getBoundingClientRect();
    if (title && (title.top < researchTabs.getBoundingClientRect().bottom || title.bottom > window.innerHeight)) {
      target.scrollIntoView({ block: "start", behavior: "instant" });
    }
  });

  // Reveal a clipped topic on user expansion, keeping the collapse control in view.
  detailsSummary?.addEventListener("click", () => {
    if (researchDetails.open) {
      // The returning sticky header must not cover the summary after a landscape collapse.
      const header = document.querySelector(".site-header");
      if (header && header.getBoundingClientRect().bottom <= 0 &&
          detailsSummary.getBoundingClientRect().top < header.offsetHeight) {
        requestAnimationFrame(() => detailsSummary.scrollIntoView({ block: "start", behavior: "instant" }));
      }
      return;
    }
    requestAnimationFrame(() => {
      if (!researchDetails.open) return;
      const heading = researchDetails.querySelector(".research-panel:not([hidden]) .research-section-header");
      if (!heading) return;

      const intro = heading.closest(".problem-overview") || heading;
      const bottom = intro.getBoundingClientRect().bottom;
      if (bottom <= window.innerHeight) return;

      const distance = bottom - window.innerHeight + 24;
      const inset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      const room = detailsSummary.getBoundingClientRect().top - inset;
      if (room > 0) window.scrollBy({ top: Math.min(distance, room) });
    });
  });

  const studyTabs = researchDetails.querySelector(".experiment-tabs");
  const streamCard = researchDetails.querySelector(".stream-evidence");
  const streamStudy = streamCard?.closest(".experiment-panel");
  const ranges = Array.from(streamCard?.querySelectorAll("button[data-chart-select]") || []);
  let restoringLink = false;

  function recordFragment(hash, replace = false) {
    if (hash !== location.hash) {
      history[replace ? "replaceState" : "pushState"](history.state, "", hash);
    }
  }

  function recordTab(tab, replace = false) {
    if (!tab) return;
    // Revisiting NF4 keeps the selected range. The plain study link means the full stream.
    const active = ranges.find(button => button.getAttribute("aria-pressed") === "true");
    const keepRange = tab.hash === "#" + streamStudy?.id && active && active !== ranges[0];
    recordFragment(keepRange ? "#" + active.getAttribute("aria-controls") : tab.hash, replace);
  }

  for (const button of ranges) {
    button.addEventListener("click", () => {
      if (!restoringLink) recordFragment("#" + button.getAttribute("aria-controls"));
    });
  }

  function selectResearchView(view) {
    for (const item of researchViews) {
      const active = item === view;
      item.panel.hidden = !active;
      item.tab.setAttribute("aria-selected", String(active));
      item.tab.tabIndex = active ? 0 : -1;
    }
  }

  function linkedTarget() {
    try {
      return document.getElementById(decodeURIComponent(location.hash.slice(1)));
    } catch { return null; }
  }

  function revealLinkedResearchView() {
    const target = linkedTarget();
    const view = researchViews.find(({ panel }) => panel.contains(target));
    if (!view) return;
    selectResearchView(view);
    for (let details = target.closest("details"); details; details = details.parentElement?.closest("details")) {
      details.open = true;
    }

    // Reuse the shared controls without recording a second history entry.
    restoringLink = true;
    const study = target.closest(".experiment-panel");
    if (study || (target === view.panel && target.contains(studyTabs))) {
      const tab = study ? studyTabs.querySelector('a[href="#' + study.id + '"]') : studyTabs.querySelector("a");
      if (tab && tab.getAttribute("aria-selected") !== "true") tab.click();
    }
    const range = ranges.find(button => button.getAttribute("aria-controls") === target.id);
    const selection = target === streamStudy ? ranges[0] : range;
    if (selection?.getAttribute("aria-pressed") === "false") selection.click();
    restoringLink = false;

    // Keep native scrolling from passing the selector or the linked chart summary.
    const destination = target === study ? studyTabs : target;
    if (target === study || range) document.documentElement.style.scrollBehavior = "auto";
    requestAnimationFrame(() => {
      if (target === study || range) document.documentElement.style.removeProperty("scroll-behavior");
      if (!researchDetails.open || linkedTarget() !== target) return;
      if (range) {
        // Wide layouts use display:contents for the range. Position the entire figure below both bars.
        const inset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + researchTabs.offsetHeight;
        window.scrollBy({ top: streamCard.getBoundingClientRect().top - inset, behavior: "instant" });
      } else {
        destination.scrollIntoView({ block: "start", behavior: "instant" });
      }
    });
  }

  for (const [index, view] of researchViews.entries()) {
    view.tab.addEventListener("click", (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      recordTab(view.tab);
      revealLinkedResearchView();
    });
    view.tab.addEventListener("keydown", (event) => {
      let next;
      if (event.key === "ArrowRight") next = (index + 1) % researchViews.length;
      else if (event.key === "ArrowLeft") next = (index + researchViews.length - 1) % researchViews.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = researchViews.length - 1;
      else if (event.key === " ") next = index;
      else return;
      event.preventDefault();
      const tab = researchViews[next].tab;
      recordTab(tab, true);
      revealLinkedResearchView();
      tab.focus({ preventScroll: true });
    });
  }

  // The shared study tabs handle selection before these events bubble.
  studyTabs?.addEventListener("click", (event) => {
    if (!restoringLink && event.defaultPrevented) recordTab(event.target.closest("a"));
  });
  studyTabs?.addEventListener("keydown", (event) => {
    if (event.defaultPrevented) recordTab(studyTabs.querySelector('[aria-selected="true"]'), true);
  });

  // Both close controls must leave a URL that reloads with the preview collapsed.
  researchDetails.addEventListener("toggle", () => {
    if (!researchDetails.open && researchDetails.contains(linkedTarget())) {
      history.replaceState(history.state, "", location.pathname + location.search);
    }
  });

  function resetResearchDetails() {
    researchDetails.open = false;
    for (const details of researchDetails.querySelectorAll("details")) details.open = false;
    selectResearchView(researchViews[0]);
  }

  resetResearchDetails();
  revealLinkedResearchView();
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) resetResearchDetails();
    revealLinkedResearchView();
  });
  // History traversal starts native fragment scrolling before hashchange.
  window.addEventListener("popstate", revealLinkedResearchView);
  window.addEventListener("hashchange", () => {
    if (!location.hash) resetResearchDetails();
    else revealLinkedResearchView();
  });
}

// Track native scrolling, including short final sections that cannot reach the
// top of the viewport. Use the same offset as the page's anchor navigation.
const navigationItems = Array.from(document.querySelectorAll(".site-header nav a"))
  .map((link) => ({ link, section: document.querySelector(link.hash) }))
  .filter(({ section }) => section);
let navigationFrame = null;

function updateActiveNavigation() {
  navigationFrame = null;
  const root = document.documentElement;
  const anchorTop = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0;
  const atBottom = window.scrollY > 0 && window.scrollY + window.innerHeight >= root.scrollHeight - 2;
  let current;
  if (atBottom) {
    // On tall screens, several links can land at the same scroll limit.
    // Honor the anchor only if its section hasn't passed the header.
    current = navigationItems.find(({ link, section }) =>
      link.hash === location.hash && section.getBoundingClientRect().top >= anchorTop - 1
    ) || navigationItems[navigationItems.length - 1];
  } else {
    for (const item of navigationItems) {
      if (item.section.getBoundingClientRect().top <= anchorTop + 2) current = item;
    }
  }
  for (const item of navigationItems) {
    if (item === current) item.link.setAttribute("aria-current", "location");
    else item.link.removeAttribute("aria-current");
  }
}

function scheduleNavigationUpdate() {
  if (navigationFrame === null) navigationFrame = requestAnimationFrame(updateActiveNavigation);
}

window.addEventListener("scroll", scheduleNavigationUpdate, { passive: true });
window.addEventListener("resize", scheduleNavigationUpdate);
window.addEventListener("hashchange", scheduleNavigationUpdate);
window.addEventListener("load", scheduleNavigationUpdate);
researchDetails?.addEventListener("toggle", scheduleNavigationUpdate);
if ("ResizeObserver" in window) new ResizeObserver(scheduleNavigationUpdate).observe(document.body);
scheduleNavigationUpdate();
