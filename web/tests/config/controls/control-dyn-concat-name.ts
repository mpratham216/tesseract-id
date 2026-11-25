// Lint control: MUST be a lint error.
export const f = (name: string) => import("https://cdn.example.test/" + name);
