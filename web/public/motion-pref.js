// Applies the saved motion choice before first paint. It never moves anything.
try {
  if (globalThis.localStorage.getItem("motion") === "off")
    globalThis.document.documentElement.setAttribute("data-still", "");
} catch {
  // Storage is blocked: nothing was saved.
}
