// Lint control: MUST be a lint error.
export const f = (h: string) => import(`${h}/a.js`);
