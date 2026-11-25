// Lint control: MUST be a lint error.
const { createElement } = require("react");
exports.a = (s) => createElement("div", { "dangerouslySetInnerHTML": { __html: s } });
