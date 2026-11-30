// Lint control: MUST be a lint error.
export const p = (s: string) => ({ [`dangerouslySetInnerHTML`]: { __html: s } });
