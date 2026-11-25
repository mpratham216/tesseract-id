// Lint control: MUST be a lint error.
export const f = (props: Record<string, unknown>, x: unknown) => {
  props["dangerouslySetInnerHTML"] = x;
};
