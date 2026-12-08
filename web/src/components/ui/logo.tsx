// The round-16 mark and name, from the header in design/v3.js (90f61c5). Colours live in logo.css.
import { useEffect, useId, useState } from "react";
import "../../styles/logo.css";

// The tower's rings, outermost first: [radius, line width, inner radius, inner line width].
const rings = [
  [147.22, 1.47, 126.61, 0.88],
  [88.33, 0.88, 75.97, 0.53],
  [53, 0.53, 45.58, 0.32],
  [31.8, 0.32, 27.35, 0.19],
  [19.08, 0.19, 16.41, 0.11],
  [11.45, 0.11, 9.85, 0.07],
];

// The letters inside the bar: [x, path].
const e = "M11 0H0V20H11M0 10H9.5";
const s =
  "M11.6 3.6A4.8 4.2 0 0 0 7.4 0H4.8A4.8 5 0 0 0 4.8 10H7.2A4.8 5 0 0 1 7.2 20H4.6A4.8 4.2 0 0 1 .4 16.4";
const letters: [number, string][] = [
  [8.6, e],
  [19.16, s],
  [30.38, s],
  [41.6, e],
  [52.16, "M0 21.3636V0H7.2A5 5.25 0 0 1 7.2 10.5H0M7 10.5L12 21.3636"],
  [63.71, "M0 21.3636L8 0L16 21.3636M2.9 13.5H13.1"],
  [77.57, "M14 4.4A8 10 0 1 0 14 15.6"],
];

const stops = (gradient: string, offsets: number[]) =>
  offsets.map((offset, i) => <stop key={offset} offset={offset} className={`${gradient}-${i}`} />);

function Mark({ play, onPlayed }: { play: boolean; onPlayed: () => void }) {
  const id = useId();
  const url = (name: string) => `url(#${id}${name})`;
  return (
    <svg
      className={`tid-mark${play ? " play" : ""}`}
      viewBox="-64 -64 128 128"
      width="24"
      height="24"
      aria-hidden="true"
      onAnimationEnd={onPlayed}
    >
      <defs>
        <radialGradient id={`${id}sky`}>{stops("sky", [0, 0.55, 1])}</radialGradient>
        <radialGradient id={`${id}glow`}>{stops("glow", [0, 0.45, 1])}</radialGradient>
        <radialGradient id={`${id}wall`}>{stops("wall", [0.7, 1])}</radialGradient>
        <radialGradient id={`${id}shade`} gradientUnits="userSpaceOnUse" cx="0" cy="0" r="92">
          {stops("shade", [0, 0.1, 0.26, 0.46, 0.7, 1])}
        </radialGradient>
        <clipPath id={`${id}clip`}>
          <circle r="64" />
        </clipPath>
      </defs>
      <g clipPath={url("clip")}>
        <circle r="64" className="base" />
        <g className="zoom">
          {rings.map(([r, width, inner, innerWidth]) => (
            <g key={r} className="ink">
              <circle r={r} className="paper" strokeWidth={width} />
              <circle r={inner} fill={url("wall")} strokeWidth={innerWidth} />
            </g>
          ))}
        </g>
        <rect className="shade" x="-200" y="-200" width="400" height="400" fill={url("shade")} />
        <circle r="15" fill={url("sky")} className="ink" strokeWidth=".8" />
        <rect x="-6" y="-6" width="12" height="12" className="lamp" />
        <path
          d="M-10.61 -10.61L-6 -6M10.61 -10.61L6 -6M10.61 10.61L6 6M-10.61 10.61L-6 6"
          className="rays"
          strokeWidth=".7"
          opacity=".8"
        />
        <circle r="57" className="glow" fill={url("glow")} />
      </g>
      <circle className="edge" r="61" fill="none" strokeWidth="6" />
    </svg>
  );
}

/** Plays the mark once after mount. `still` shows the final frame and ends any play for good. */
export function Logo({ markOnly = false, still = false }: { markOnly?: boolean; still?: boolean }) {
  const [play, setPlay] = useState(false);
  if (play && still) setPlay(false);
  useEffect(() => {
    // Checked now, not in the frame callback: a hidden tab gets no frame until it is shown.
    if (document.hidden || matchMedia("print, (prefers-reduced-motion: reduce)").matches) return;
    const frame = requestAnimationFrame(() => setPlay(true));
    return () => cancelAnimationFrame(frame);
  }, []);

  return (
    <span className="tid-logo" role="img" aria-label="Tesseract ID">
      <Mark play={play} onPlayed={() => setPlay(false)} />
      {!markOnly && (
        <svg className="tid-name" viewBox="0 0 121.4 20" width="145.7" height="24" aria-hidden="true">
          <g fill="none" stroke="currentColor">
            <path
              strokeWidth="1.8"
              d="M0 0.9H95.91M3.6 0V20M92.31 0V20M101.41 0V20M106.91 0.9V19.1H111.41A9 9.1 0 0 0 111.41 0.9Z"
            />
            {letters.map(([x, d]) => (
              <path key={x} strokeWidth="2.727" transform={`translate(${x} 5.9) scale(0.66)`} d={d} />
            ))}
          </g>
        </svg>
      )}
    </span>
  );
}
