import { useId, type ReactNode } from "react";

/** A flat, hairline-ruled section: no card, no shadow. */
export function Panel({ title, children }: { title: string; children?: ReactNode }) {
  const id = useId();
  const empty = children === undefined || children === null || children === false || children === "";
  return (
    <section aria-labelledby={id} className="border-y border-line px-5 py-4 wrap-anywhere">
      <h2 id={id} className="mb-1 text-t2 font-semibold">
        {title}
      </h2>
      {empty ? <p className="text-text-muted">No data</p> : children}
    </section>
  );
}
