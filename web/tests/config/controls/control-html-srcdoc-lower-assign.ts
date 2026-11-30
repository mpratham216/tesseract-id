// Lint control: MUST be a lint error.
export const a = (iframe: HTMLIFrameElement, x: string) => {
  iframe.srcdoc = x;
};
