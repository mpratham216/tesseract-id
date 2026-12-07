import { CircleCheck, CircleQuestionMark, OctagonX, TriangleAlert } from "lucide-react";

// Exact strings only: anything else, however close, is UNKNOWN.
function look(verdict: unknown) {
  switch (verdict) {
    case "PASS":
      return { word: "PASS", Icon: CircleCheck, tone: "bg-verdict-pass-bg text-verdict-pass" };
    case "FAIL":
      return { word: "FAIL", Icon: OctagonX, tone: "bg-verdict-fail-bg text-verdict-fail" };
    case "RISK":
      return { word: "RISK", Icon: TriangleAlert, tone: "bg-verdict-risk-bg text-verdict-risk" };
    default:
      return { word: "UNKNOWN", Icon: CircleQuestionMark, tone: "border-dashed bg-surface-sunken text-text" };
  }
}

export function VerdictBadge({ verdict }: { verdict?: unknown }) {
  const { word, Icon, tone } = look(verdict);
  return (
    <span
      data-verdict={word}
      className={`inline-flex items-center gap-1.5 border-2 border-current px-2 py-0.5 text-t1 font-bold tracking-wide ${tone}`}
    >
      <Icon aria-hidden="true" className="size-[1.25em] shrink-0" />
      {word}
    </span>
  );
}
