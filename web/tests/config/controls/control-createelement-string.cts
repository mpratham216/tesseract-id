// Lint control: MUST be a lint error.
import { createElement } from "react";
export const a = (s: string) => createElement("div", { "dangerouslySetInnerHTML": { __html: s } });
