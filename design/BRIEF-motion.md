# Graph motion (TES-19), added to the v3 pages task
PO, 2026-11-25: the impact graph and all other graphs feel static; animate them a little. Motion must explain, not decorate.
- **Bars and stacked weeks:** grow once from zero when first seen (about 400 to 600 ms, staggered), in the order they are read. The numbers are printed at their final value from the first frame; never count up (a half-grown number could be read as the result).
- **Sign-in lanes:** today's lane draws step by step, then the changed lane, and it stops at the step that breaks: the break is the last thing to land.
- **Impact graph:** edges draw outwards from the change; then one slow dot travels the affected path and stops at the break (or splits for RISK, or arrives for PASS). Pointing at or focusing a node brings its path forward and quiets the rest; leaving restores it. Nodes never drift about.
- **State element:** as it is.
- **Small touches:** hover and focus on rows and bars; opening a folded section slides; 150 to 250 ms.
- **Replay** button per graph group. The travelling dot is the only motion that repeats: at most 3 times, then it rests. One thing moves at a time apart from the logo.
- Everything stops with the header's Pause; `prefers-reduced-motion` and print show the final state at once. Without script the final state shows too. Verdict, reason and counts are readable immediately and never wait for motion. No flashing. Colour meanings unchanged. CSS and small script in v3.css and v3.js, transform and opacity (stroke-dashoffset allowed for lines).
- Check: final state identical to today's still; keyboard can do what the pointer does; a frame strip png/graph-motion-frames.png (5 points). Say what is UNVERIFIED.
