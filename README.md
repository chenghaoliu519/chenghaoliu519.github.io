# Chenghao Liu — Academic homepage

A lightweight, responsive academic homepage for GitHub Pages.

**Website:** https://chenghaoliu519.github.io/

## Files

- `index.html`: biography, research areas, publication, background, and contact.
- `styles.css`: responsive layout, typography, and print styles.
- `theme.css` and `theme.js`: shared light/dark palettes and the accessible
  navigation toggle, including diagram and chat colors.
- `site.js`: optional email-copy control, navigation highlighting, and a bottom
  close control for the research details.
- `chatbot/`: Mochi's bilingual public-knowledge guide, optional Groq-backed
  Cloudflare Worker, tests, and deployment instructions.
- `assets/mochi.svg`: the small vector cat used by the guide.
- `assets/favicon.svg`: vector favicon.
- `assets/social-card.svg` and `assets/social-card.png`: editable source and
  1200 × 630 sharing image, referenced by Open Graph and Twitter card metadata.
- `assets/fonts/`: self-hosted DM Sans and Instrument Serif fonts, with their
  SIL Open Font License files.
- `404.html`: not-found page.
- `robots.txt` and `sitemap.xml`: search-engine discovery.

No framework, build step, package installation, remote fonts, analytics,
or third-party scripts are required. The main content, links, and expandable
publication summary work without JavaScript.

The optional chat uses a separate Cloudflare Worker and Groq. Its keys are kept
in GitHub Actions / Worker secrets, never in site assets. It only receives the
visitor's question and up to three recent question-and-answer pairs, and answers
from public profile information. The chat discloses the external processing and labels curated
fallback answers when the model is unavailable. See [chatbot setup](chatbot/README.md).

The public contact address is `liuchenghao97@gmail.com`. Update both `mailto:`
links and the visible address in `index.html` when changing it; the copy button
reads the address directly from the contact link.

## Local preview

From the repository directory:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000`.

## Publishing

GitHub Pages publishes the root of the `main` branch. `.nojekyll` ensures the
files are served as a plain static site. Push changes to `main` to update it.

When changing `styles.css`, update the stylesheet query in `index.html` and
`404.html` to the first 12 characters of its SHA-256 hash. This keeps new HTML
from being paired with a cached stylesheet from a previous layout.
Apply the same rule to the script query in `index.html` when changing `site.js`.
Refresh the `theme.css` and `theme.js` queries in both HTML pages when changing
them, and the `chatbot/guide.css` and `chatbot/guide.mjs` queries in `index.html`
when changing the chat interface.

## Appearance

The navigation's moon/sun button switches between light and dark mode. A first
visit always uses the light theme; a manual choice is saved under
`chenghao-theme` in browser local storage and synchronized across tabs. The
small external theme script runs before styles paint and follows the existing
CSP. If storage is unavailable, the toggle still works for the current tab.
Without JavaScript, the CSS uses the light theme. The 404 page shares
the theme, while print output always uses the light palette.

Palette values live in `theme.css`. Diagrams use the same CSS variables as the page rather than an
inversion filter. Mochi's artwork retains its original colors on themed panels.

## Content scope

This public repository contains only the website. It intentionally excludes
the full CV, private manuscripts, raw experimental records, research
source code, phone numbers, and personal photographs. Do not copy private
project archives or credentials into this repository.

The publication summary and project page link to the [arXiv PDF](https://arxiv.org/pdf/2612.08211).
The site does not host a separate copy of the paper. The research data retains
the SHA-256 of the original camera-ready PDF for provenance.
The three approved poster components are integrated into Problem, Method, and
Experiments as responsive HTML and inline SVG. Readers see the measured
motivation landscape, the control loops, and the experimental evidence directly.
The original PNGs remain preserved at `assets/figures/spirit-motivation-v06.png`,
`assets/figures/spirit-method-v32.png`, and `assets/figures/spirit-results-v23.png`.
These are exact copies of the supplied versions; keep future replacements
versioned. The separate method-flow PDF is published at
`assets/papers/spirit_flow.pdf`.

The publication summary links the author-supplied
complete poster at `assets/figures/spirit-poster-neurips2026.png` and the presentation
PDF at `assets/slides/SPIRIT-NeurIPS2026.pdf`. These are exact source copies of the
supplied exports. The presentation link carries a content hash to refresh updated exports. The latest supplied `results/results.png`
is byte-identical to the versioned V23 figure already used for the results
disclosure. The poster and presentation confirm the comparison scopes and
broader HumanEval, architecture, and batching evaluations.

The public descriptions follow paper Appendix C.7 and the presentation's
long-stream study: 2.46× pooled decode speedup and 2.48× for the best full-stream
run. The publication headline labels NF4 self-drafting and the 1,000-request
stream. The FP16 maximum remains 1.74×; these maxima come from their respective
settings. Google Scholar is available in the introductory links.

The V23 results copy is checked against its supplied data and provenance:
SPIRIT leads SWIFT and D&V in all nine Table 1 settings. SpecBench's +17.2%
compares full-stream throughput (1.462 / 1.247), including online exploration
and updates; it is separate from the six post-adaptation task means. Reuse adds
9.8–10.3% over the no-reuse variant in two 600-request streams, each changing
tasks every 100 requests.

The sustained NF4 evaluation uses eight runs with distinct controller seeds.
Each starts from an empty controller and serves the same ordered 1,000-request
TinyStories stream with LLaMA-2-13B, fused NF4 self-drafts, and full FP16
verification on one RTX A6000. Pooled speedup uses each method's token and time
totals across runs. Decode timing includes online search and profile updates;
it excludes prefill, model loading, and one-time draft setup.

The +23.6% NF4/FP16 throughput ratio and 95% CI of +21.4–26.3% come from the
separate three-task LLaMA-2-13B comparison (Table 5). Both variants keep the
same FP16 verifier and optimize configurations separately. This three-task
comparison and the 1,000-request study are separate evaluations.

The motivation table comes from the V06 figure's fixed-configuration sweep:
LLaMA-2-13B, CNN/DM, FP16, 21 skip ratios × 24 patterns, and the same 24 prompts
per configuration. The highest-acceptance configuration has 99.406% acceptance
and 24.358953 tokens/s; the highest-throughput configuration has 98.020%
acceptance and 26.394627 tokens/s. The highlighted approximately 96–98%
acceptance band spans 21.987234–26.394627 tokens/s. This is an observed band
selected in the sweep, not a confidence interval or an online SPIRIT speedup.
The page rounds these numbers for display.

## Presentation

The acceptance announcement is temporarily hidden. To show it again, remove
the `hidden` attribute from `<a class="announcement">` in `index.html`; update
its text as appropriate. It occupies no space while hidden. The publication's
venue and status remain visible independently.

The introduction stays left-aligned. The publication pairs its title and short
description with a compact conceptual diagram on desktop, stacking them on
mobile. The header contains navigation only; the publication omits the author
row. The `SPIRIT details` section contains Problem, Method, and Experiments as mutually exclusive,
keyboard-accessible tabs. The homepage opens with details collapsed by default.
Links such as `/#spirit-method`, `/#spirit-experiments`, and `/#experiment-nf4`
open the requested topic or study. Clicking a tab adds a browser history entry.
Arrow keys, Home, End, and Space update the current entry. Closing the details
clears the detail fragment. Load `site.js` after `research.js` so study selection
is ready when the homepage restores a shared link.
Profile reuse stays inside Method. The introduction, top-level publication
preview, Paper / Poster / Slides PDF links, and the two 2.48x headlines remain.

Problem uses three numbered sections: the mechanism connecting token yield
and execution rate, two complementary views of measured throughput, and the
resulting design implication. Concept cards, highlighted measurement pairs,
and labeled caption notes clarify this progression.

Problem combines a layer-skipping schematic with the 400-configuration
acceptance plot and the complete 504-configuration ratio landscape. The latter
shows the best observation, median, and interquartile range at each of 21 ratios.
The spread is a distribution over configurations, not a confidence interval.

Method uses readable HTML labels and vector illustrations for productive
windows, calibrated boundary updates, ratio-first search, and request-head
profile reuse. Its four reuse outcomes are immediately visible. “Search details”
and “Profile reuse details” retain deeper algorithm explanations and start closed.
Method introduces the self-draft configuration and throughput objective, then
uses numbered sections for productive within-request search and cross-request
profile reuse. Step cards show the decoding loop; separate profile and outcome
cards explain reuse. Search and reuse details stay collapsed initially. The
disclosures retain ordinary keyboard-accessible details/summary behavior.

Within-request score Q uses length correction and EMA; cross-request matching
uses raw head throughput and acceptance. Request-head trial outputs are not
committed. The confidence plot and layer masks are explicitly schematic.

Experiments uses three mutually exclusive subpages: Models & tasks contains
the nine FP16 comparisons, SpecBench, and matched-batch results; NF4 decoding
contains sustained decoding and the separately labeled paired precision study;
Online adaptation contains configuration discovery, update costs, and reuse.
The experiment overview pairs the conclusion with the two headline metrics.
Outlined topic choices introduce each subpage; model tables highlight the SPIRIT
column and result surfaces group each chart with its measurement scope. The
main research navigation and request-range controls share rounded pill styling.

Each experiment subpage introduces its conclusion, then numbers its evidence
groups. Models & tasks progresses from matched FP16 comparisons to SpecBench
and batched serving. NF4 decoding gives the sustained stream a full-width
feature and places the separate precision study below it. Online adaptation
separates configuration discovery, update cost, and profile reuse; its objective
ablation sits in a supporting panel. Measurement scopes remain beside the
corresponding evidence.

The Experiments link initially shows Models & tasks. The NF4 range controls link
to `/#stream-early` for the first 50 requests and `/#stream-full` for all 1,000.
The original `/#experiment-nf4` link opens the study with the full stream selected.
The sustained figure separates setup, aggregation, and decode timing into labeled paragraphs;
longer captions use paragraph breaks. Captions and source notes increase to 13px
on screens up to 600px wide. Published Figure 3a columns are
used deliberately, including the requested SPIRIT endpoint of 1.61×. All 27
discovery observations and all 1,000 prefixes of the eight sustained runs are
retained. Straight segments connect observations; no smoothing, extrapolation,
or time-zero measurement is introduced. Full-stream and post-adaptation
SpecBench scopes, normalized timing and latency, and independent precision
and long-stream studies stay distinct.

The paper-aligned detail explains why prefix growth requires length calibration:
within-request selection uses the calibrated, smoothed score Q, while profile
matching uses raw request-head throughput and acceptance without task labels.
Search details include a measure–calibrate–smooth sequence and remain closed
initially. The Method introduction states that full-target verification preserves
the target distribution; a shared experiment note explains online decode timing.

The configuration-discovery figure explains the final-selection gap. A companion
ablation table includes the fixed-ratio (r = 0.5) variant with pattern refinement
retained, using arithmetic means of Table 4's three task values. A broader-validation
block adds Table 6's three architecture comparisons (BF16 verifier, BF16/NF4 drafts)
and Table 2's two greedy HumanEval results. These are point estimates with direct
paper references; HumanEval pass@1 matches AR in the displayed greedy settings.
The frozen data records the paper/PDF hashes, raw fixed-ratio task values, and
architecture confidence intervals. Existing curves and headline scopes are retained.

The native SVGs are deterministically rendered from
`assets/data/spirit-research.json` by `scripts/render_research.py` and the three
templates under `scripts/research/`. The data preserves the adopted poster's
frozen values and records source hashes; no GPU measurements are rerun.
After editing a template, figure data, `styles.css`, `research.css`, or `research.js`, run:

    python3 scripts/render_research.py
    python3 scripts/render_research.py --check

Commit the rebuilt `index.html` with its sources. The renderer uses Python's
standard library and updates the site/research stylesheet and research script content hashes.
Graphs have SVG titles and descriptions, theme-aware colors, responsive labels,
and adjacent HTML conclusions. The sustained graph has accessible full-stream
and first-50-request controls; both ranges remain readable without JavaScript
and in print. All experiment subpages remain visible without JavaScript and in
print. Mochi's experiment source links open the matching main tab and subpage;
links to individual figure anchors also reveal their containing subpage.
Materials guidance describes the integrated charts rather than poster disclosures.


The sharing image is not displayed in the page body. When updating it, render
`assets/social-card.svg` at 1200 × 630 with the local DM Sans font loaded, and
replace `assets/social-card.png`. Update the image alt text in `index.html` if
the image content changes. Preview refresh timing depends on the sharing platform.

## Standalone SPIRIT project page

https://chenghaoliu519.github.io/spirit/ is the paper's canonical standalone URL.
The homepage links to this exact address; its existing collapsed research details
are retained. The project page adds the paper title, authors, affiliation,
material links, citation, and its own sharing image.

The title uses a generous type size. A compact masthead places the unlinked
NeurIPS mark and year at the upper left and the linked UTA primary logo at the
upper right, aligned with the reading column. The bold SPIRIT in the centered
paper title is plain text. Authors and a compact row of material links complete
the title area. Paper is the primary filled button; Slides and Poster use quiet
surface fills. All three have 44-pixel targets, matching icons, and explicit
keyboard focus outlines. Repeated external-link arrows are omitted; accessible
labels identify each file type and the new-tab behavior.

The title area leads directly into the section navigation and article. Speedup
values and their measurement scope appear in Results; the output-distribution
guarantee is explained in Method. The masthead avoids repeating those findings. Overview introduces selected
evidence after explaining the core idea.
Only the section navigation stays at the top while reading; the masthead scrolls
away. The theme toggle sits beside the section tabs. Mobile retains the same
order and button hierarchy without shrinking the title or author text. Print
output keeps the written affiliation with the authors. Logo provenance is
documented in assets/brand/README.md.

Overview introduces the throughput-driven idea with one coordinated animation:
proposal, full-target verification, committed output, calibrated adaptation,
and cross-request profile recall. A single animation clock connects the motion
and feedback; illustrative timing is not an experimental speed comparison.
Play/pause and phase controls support keyboard interaction. Motion pauses
offscreen, in another section or background tab, and while printing. Reduced
motion and no-JavaScript views retain a readable static explanation.

The impact section leads with the 2.48x NF4 and 1.74× FP16 maxima, derived
from the frozen research JSON, with each result's setting and timing context.
Three concise statements connect these outcomes to productive search, profile
reuse, and preservation of the target distribution. Detailed plots, pooled
results, and baseline comparisons remain in Results.

Overview, Problem, Method, and Results share one reading area and a single
navigation below the title area. Overview is selected on entry. With JavaScript,
one view is visible at a time; Results contains three experiment subpages in a
compact, nonsticky selector. Main navigation and experiment clicks create
browser history; arrow keys, Home/End, and Space replace the current fragment.
Direct links reveal the required view, disclosure, and chart range before
scrolling. Search and profile-reuse details start closed.

The project wrapper lives in scripts/research/project.html. The Overview lead
in scripts/research/overview.html summarizes the paper. The standalone shell, research layout, and
behavior live in spirit/project.css, spirit/content.css, and spirit/project.js.
The renderer builds both index.html and spirit/index.html from shared research
templates and frozen data. It reuses the homepage's overview diagram and versions
page styles, scripts, and slides by content. After editing these sources, run:

    python3 scripts/render_research.py
    python3 scripts/render_research.py --check

Commit the regenerated pages with their sources. spirit/spirit.bib supplies the
downloadable and displayed citation. Do not add unverified DOI, proceedings
pages, or code-release links. Render spirit/social-card.svg at 1200 × 630 with
the bundled DM Sans and Instrument Serif fonts to update its PNG.

The standalone reader uses one centered column, sans-serif section headings,
and consistent finding–figure–caption order. The three FP16 model tables become
one grouped table with the same nine settings and values. Method steps run
vertically; configuration, equation, and profile diagrams retain their scientific
meaning. Repeated metric rows, chapter numbers, navigation hints, and previous/
next footers are omitted. Scientific SVGs and figure captions are unchanged.

The citation, search details, and profile-reuse details use native
disclosures. Architecture and HumanEval evidence is a supplementary disclosure
that starts closed after enhancement and opens when directly linked. Without
JavaScript, all reading views and experiment subpages are visible, and the
supplementary evidence stays open. Printing exposes all views, supplemental
evidence, both chart ranges, and BibTeX, then restores disclosure preferences.
The personal homepage retains its existing research layout and behavior.
