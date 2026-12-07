# Tokens, round 16 (the round 14b look)
Light and dark from one set; `color-scheme: light dark` picks the side. Text is 4.5:1 or more, controls 3:1, both themes.
```css
:root { color-scheme: light dark;
  --bg: light-dark(#f6f6f5, #121213); --sunken: light-dark(#efefee, #0d0d0e);
  --surface: light-dark(#ffffff, #1a1a1b); --text: light-dark(#1d1d1f, #ededec);
  --text-muted: light-dark(#55555a, #a9a9ad); --line: light-dark(#d4d4d6, #3a3a3d);
  --control: light-dark(#76767b, #8a8a90); --verdict-fail: light-dark(#a3191f, #ff9a8f);
  --verdict-fail-bg: light-dark(#fbeceb, #2e1a19); --verdict-risk: light-dark(#8a4b00, #f3bd5a);
  --verdict-risk-bg: light-dark(#fbf1e3, #2b2316); --verdict-pass: light-dark(#1d6b3c, #7dd8a0);
  --verdict-pass-bg: light-dark(#e9f3ec, #17261c);
  --focus: var(--text);
  /* the one warm accent: only the mark's sky cell and its light, never text, buttons, borders or bars */
  --accent-sky: #fff6e4; --accent-gold: #f2d29c; --accent-lamp: #d99a4e;
  --mark-edge: light-dark(#1d1d1f, #d6d4d0);
  --hero: radial-gradient(130% 90% at 30% 0%, light-dark(#fdfbf7, #262320), light-dark(#f5f2ed, #1c1b19) 55%, light-dark(#ece9e4, #141413)); /* sign-in left pane only */
}
```
Assets: `logo/tesseract-mark-{light,dark,mono}.svg`, `logo/tesseract-favicon.svg`. Motion: Inside out, 1.5 s once, Calm easing (.45,0,.55,1); none under reduced motion.
