// Lint control: MUST be a lint error.
export const f = (el: HTMLElement, s: string) => {
  el.insertAdjacentHTML("beforeend", s);
};
