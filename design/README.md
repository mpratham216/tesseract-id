# Tesseract console: design directions (TES-19)

Static mock-ups with synthetic data. Open any `.html` file in a browser. Add `?theme=light` or `?theme=dark` to force a theme. Renders are in `png/`.
Evidence ids and field names are **provisional**: `contracts/` does not exist yet.

| File | What |
|---|---|
| `direction-a.html` | Verdict review, direction A |
| `direction-b.html` | Verdict review, direction B (recommended) |
| `change-list.html` | Home: queue of changes, direction B |
| `impact-graph.html` | Identity graph and the same graph as a table, direction B |

## The two directions

**A, written opinion.** Reads like a signed audit finding. The headline is the consequence, in serif type. Sections are questions, and each has its evidence in the right margin. Good for sharing, printing and people outside IAM. Weak for daily work: about a quarter longer at 1440 px, and before and after are only compared in a table.

**B, trace bench.** Works like a test bench. The same sign-in runs on two lanes, today and after the change, and the lanes split at the step that breaks. Dense sans-serif type, three answers at the top (what, who, why), and an evidence register that stays in view. The lanes are a real table, so screen readers get the same content.

**Recommendation: B.** The reader is an engineer checking *where* the chain breaks, and the lanes show that without reading. The pattern should also suit RISK (mark the approximated step) and PASS (identical lanes), but those are not drawn yet. Keep A's layout as a candidate for an exported report.

## Decisions
- **Unchanged settings appear in the diff.** One field changes, but the failure comes from three unchanged ones.
- **"Who loses" includes apps.** No user loses access here; the apps lose their second factor.
- **Gaps answer one question:** "Can it change this verdict?" RISK rows in the queue name the approximated part.
- **Verdict shapes differ** (octagon, triangle, circle), always with the word. Graph lines also differ by weight and dash.
- **The browser counts nothing.** Filters hide rows; totals stay as the engine returned them, labelled "before filtering".
- **The suggested fix says "not yet verified"**, and AI wording is labelled.
- **No approve or reject buttons** until the Product Owner decides question 1.
- Local system fonts only. The built console needs self-hosted fonts.

## Tokens
Each token is one `light-dark()` variable. All four pages use the same names.

| Token | B light | B dark | A light | A dark |
|---|---|---|---|---|
| `--bg` | `#e9eef0` | `#0f161b` | `#f6f2ea` | `#1b1916` |
| `--surface` | `#ffffff` | `#182128` | `#fffdf8` | `#24211d` |
| `--surface-sunken` | `#f3f6f7` | `#121a20` | `#eee8dc` | `#2e2a25` |
| `--text` | `#14202a` | `#e6edf1` | `#231f1a` | `#ede7dc` |
| `--text-muted` | `#4c5b66` | `#a5b4be` | `#5e554a` | `#b8ad9d` |
| `--line` | `#c9d2d7` | `#33424c` | `#d5cbbb` | `#453f37` |
| `--control` | `#6d7c86` | `#7d8f9b` | `#857a6a` | `#938776` |
| `--link` | `#1d4f8f` | `#8cbcff` | `#5b2f6e` | `#d7b0e8` |
| `--focus` | `#1d4f8f` | `#8cbcff` | `#5b2f6e` | `#d7b0e8` |
| `--verdict-pass` | `#0b6b3a` | `#6bd699` | `#14603a` | `#7dd3a0` |
| `--verdict-pass-bg` | `#e0f4e8` | `#12301f` | `#e3f0e4` | `#1b3325` |
| `--verdict-fail` | `#b00020` | `#ff8f98` | `#9e1b1b` | `#ff9d90` |
| `--verdict-fail-bg` | `#fde8ea` | `#3a1a20` | `#fae6e0` | `#43201b` |
| `--verdict-risk` | `#854800` | `#f5b94d` | `#7d4600` | `#f0bb60` |
| `--verdict-risk-bg` | `#fff1d6` | `#35280f` | `#fbedd0` | `#3b2c12` |

Type: B uses Bahnschrift headings, Segoe UI body at 14 px and Cascadia Mono ids; A uses Georgia at 17 px. All have generic fallbacks.
Computed contrast: text at least 4.5:1 on the surfaces it uses (lowest 5.6), control borders at least 3:1 (lowest 3.4).

## Open questions for the Product Owner
1. Does the console **record a decision** (approve, reject, exception), or only show the verdict while decisions stay in the change tool?
2. May reviewers see **real user names**, or pseudonyms by default with an audited reveal?
3. Is **FAIL** final, or can a named role override it?
4. Which is the home order: verdict first (as drawn), deadline first, or "assigned to me"?
5. Is the plain-English summary **AI-drafted and labelled** (as drawn), or template text only?
6. How should a change with **no verdict yet** (running, engine error, stale snapshot) look? Not drawn.
7. When no vendor simulator exists for a step (the trusted claim here), is FAIL still right? Drawn as FAIL, following "confirmed where one exists".
