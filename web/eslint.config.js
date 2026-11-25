import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

// esquery regexes cannot contain "/", so protocol-relative URLs are matched as \x2f\x2f.
const remote = String.raw`/^(https?:|\x2f\x2f)/i`;
const html = "Property[key.%s='dangerouslySetInnerHTML']";

export default tseslint.config(
  { ignores: ["dist", "storybook-static", "tests/config/controls"] },
  // Inline eslint-disable comments must not be able to switch the security rules below off.
  { linterOptions: { noInlineConfig: true } },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  reactHooks.configs.flat.recommended,
  {
    files: ["**/*.{js,jsx,mjs,ts,tsx,mts}"],
    rules: {
      "no-restricted-syntax": [
        "error",
        // JSX attribute, spread objects and createElement props (identifier or string key).
        ...[
          "JSXAttribute[name.name='dangerouslySetInnerHTML']",
          html.replace("%s", "name"),
          html.replace("%s", "value"),
        ].map((selector) => ({ selector, message: "Untrusted text renders as text only." })),
        // import, export ... from, export * and import(), plain or template literal.
        ...[
          `ImportDeclaration[source.value=${remote}]`,
          `ExportAllDeclaration[source.value=${remote}]`,
          `ExportNamedDeclaration[source.value=${remote}]`,
          `ImportExpression[source.value=${remote}]`,
          `ImportExpression[source.quasis.0.value.raw=${remote}]`,
        ].map((selector) => ({ selector, message: "No remote imports." })),
      ],
    },
  },
);
