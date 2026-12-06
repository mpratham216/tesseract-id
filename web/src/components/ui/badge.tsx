/** A neutral label. With nothing to say it renders nothing, not an empty box. */
export function Badge({ children }: { children?: string }) {
  if (!children) return null;
  return (
    <span className="inline-block max-w-full border border-control px-2 text-t0 wrap-anywhere text-text">
      {children}
    </span>
  );
}
