# Round 2 design research (TES-19)

Read on 2026-11-24. Claims come from the linked page unless marked **[ours]** (our design decision) or **UNVERIFIED**. Patterns only; our look is original. Pages were read as text: no product was operated and no screenshot was copied.

## 1. Maester
- 3.0 report redesign (merged): a sidebar that "lists only the views that have something to show": overview, action plan, all tests, changes since last run, affected objects. [PR 2646](https://github.com/maester365/maester/pull/2646)
- Its overview has pass rate with a trend over the last 10 runs, KPI cards, "Fix these first" (severity, user impact, effort) and failures by severity; the all-tests view has attribute filters, grouping and a text filter. [PR 2646](https://github.com/maester365/maester/pull/2646)
- The docs site still offered 3.0 as "Get the preview" when read. [Docs](https://maester.dev/docs/intro)
- 2.2 sorted critical findings to the top and hid filtered NotRun results by default. [2.2](https://maester.dev/blog/maester-2-2)
- 2.3 "Affected objects" turns the drill-down around: each object, with every check that points at it. [2.3](https://maester.dev/blog/maester-2-3)
- 2.3 fixed a script injection: a crafted display name could run script when the report was opened. [2.3](https://maester.dev/blog/maester-2-3)
- History is also a comparison of result files, by default the two newest. [Compare-MtTestResult](https://maester.dev/docs/commands/Compare-MtTestResult/)

**Learn [ours]:** start from what needs action; offer "by check" and "by affected object"; show change since the last run; treat every vendor name as untrusted text.
**Do not copy [ours]:** layout, icons, product artwork or wording. No pass rate as a headline: Maester scores a tenant, we judge one change at a time. Nothing "not run" is hidden: what we could not model must stay visible. No remote icons.

## 2. Comparable consoles
- **Microsoft Secure Score:** History tab with a score graph, date range and category filter; trend views include regression and risk accepted. [Microsoft Learn](https://learn.microsoft.com/en-us/defender-xdr/microsoft-secure-score-history-metrics-trends)
- **AWS Security Hub CSPM:** widgets can be added, removed and filtered; one shows new daily findings over 90 days. [AWS docs](https://docs.aws.amazon.com/securityhub/latest/userguide/dashboard.html)
- **Trunk Flaky Tests (CI):** counts carry a 10-day sparkline; rows of the top-10 tables link to the test's details. [Trunk docs](https://docs.trunk.io/flaky-tests/dashboard.md)
- **Allure (CI):** separates snapshots from trends; trend charts need stored history. [Allure docs](https://allurereport.org/docs/visual-analytics.md)

**Learn [ours]:** every number opens its rows; show the date range; say so when history is too short. Keep "risk accepted" apart from PASS, but do not draw it until PO question 1 in `README.md` is answered. No customisable widgets this round.

## 3. Right-side navigation
**Against**
- NN/g eye tracking: 80% of fixations on the left half of the page, 20% on the right. [NN/g](https://www.nngroup.com/articles/horizontal-attention-leans-left/)
- NN/g recommends the left for vertical navigation: likely to be noticed and scanned there. [NN/g](https://www.nngroup.com/articles/vertical-nav/)
- The right rail is a usual place for adverts, so users sometimes ignore what is there. [NN/g](https://www.nngroup.com/articles/banner-blindness-old-and-new-findings/)

**For**
- Poynter Eyetrack III (2004, news home pages): more fixations and longer viewing with right-column than left-column navigation. The authors say novelty may explain it; none of the 25 sites they surveyed used it. [Poynter](https://www.poynter.org/?p=24963)
- This evidence is from websites. For expert daily users of a dense console, neither side is proven better: **UNVERIFIED**; test with 3 to 5 engineers **[ours]**.

**Conclusion [ours]:** feasible, and what the PO asked for, but it costs visibility and competes with the evidence register, which round 1 put on the right.

**How to make it work**
- Same items in the same relative order on every page. [WCAG 3.2.3](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html)
- Focus order must be logical and should reinforce the visual reading order. [WCAG 2.4.3](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)
  **[ours]** DOM order: skip links (main content, navigation), header, main, evidence, navigation, so Tab order matches left to right.
- No two-dimensional scrolling at 320 CSS px, with exceptions such as data tables. [WCAG 1.4.10](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)
  **[ours]** At phone width the rail becomes a labelled "Menu" button in the header that opens the same list in normal flow. Escape closes it and focus returns to the button.
- **[ours]** Expanded about 200 px, icon and word; collapsed about 56 px with the name visible on hover and focus. Mark the current page with `aria-current`, weight and a bar, never colour alone.
- **[ours]** Style the rail as app chrome (full height, own edge) so it does not read as a side promotion. Keep the product mark and page title top left.
- **[ours]** Evidence register: move it off the right edge, to a bottom dock or a section under the lanes, opened from evidence ids. Never two right-hand columns side by side.

## 4. Charts for verdict data
- Stacked bars suit part-to-whole over time; aim for four stacks at most. [GOV Analysis Function](https://analysisfunction.civilservice.gov.uk/support/communicating-analysis/introduction-to-data-visualisation-e-learning/module-7-stacked-bar-charts/)
- ONS says three or four parts at most, and that not all data suits stacking. [ONS](https://digitalblog.ons.gov.uk/2017/08/17/stacking-the-bars-in-your-favour/)
- A complex chart needs a short description and a full text equivalent, available to everyone. [W3C WAI](https://www.w3.org/WAI/tutorials/images/complex/)

| Question (chart title) | Form [ours] |
|---|---|
| How many changes got each verdict, per week? | Stacked bars, 3 segments, FAIL on the baseline, values printed, pattern plus colour |
| What is waiting, and for how long? | Horizontal bars by age band, linked to the list |
| Where do failures come from? | Sorted horizontal bars by failing check, linked to rows |
| What is covered per vendor? | Matrix: exact, approximated, not modelled, in words |
| What does this change do to sign-ins? | Paired before and after bars from the engine's replay totals |
| Which step could not be modelled (RISK)? | Step strip with the approximated step hatched and named |

Avoid **[ours]:** gauges, donuts, 3D, score dials, dual axes, colour-only legends. Zero-based bars only. Each chart shows its "as of" time, source run id, evidence link and an equivalent table.

## Not checked
The products were read about, not used. Similar logos of other products called Tesseract, and trademark clearance: **UNVERIFIED**. Our rail and chart choices have no user test: **UNVERIFIED**.
