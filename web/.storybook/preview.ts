import type { Preview } from "@storybook/react-vite";
import "../src/styles/index.css";

const preview: Preview = {
  // Any axe violation fails `pnpm test:stories`; target-size (WCAG 2.2) is off in axe by default.
  parameters: { a11y: { test: "error", config: { rules: [{ id: "target-size", enabled: true }] } } },
};
export default preview;
