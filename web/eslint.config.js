import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

// esquery regexes cannot contain "/" or "\", so they are written \x2f and \x5c.
// Remote: leading blank, http(s):, data:, protocol-relative, or backslash (UNC).
const remote = String.raw`/^(\s|https?:|data:|\x2f\x2f|\x5c)/i`;
const sink = String.raw`/^(innerHTML|outerHTML|insertAdjacentHTML|dangerouslySetInnerHTML|[sS][rR][cC][dD][oO][cC])$/`;

export default tseslint.config(
  { ignores: ["dist", "storybook-static", "tests/config/controls"] },
  // Inline eslint-disable comments must not be able to switch the security rules below off.
  { linterOptions: { noInlineConfig: true } },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  reactHooks.configs.flat.recommended,
  {
    // One rule list for every script extension.
    files: ["**/*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}"],
    rules: {
      "no-restricted-syntax": [
        "error",
        // HTML sinks: JSX attribute, object key (name, string, template), member access (dot, ["x"], [`x`]).
        ...[
          `JSXAttribute[name.name=${sink}]`,
          `Property[key.name=${sink}]`,
          `Property[key.value=${sink}]`,
          `Property[key.quasis.0.value.raw=${sink}]`,
          `MemberExpression[property.name=${sink}]`,
          `MemberExpression[property.value=${sink}]`,
          `MemberExpression[property.quasis.0.value.raw=${sink}]`,
        ].map((selector) => ({
          selector,
          message: "HTML sinks are banned: untrusted text renders as text only.",
        })),
        // Static import / re-export of a remote source; import() only of a plain, non-remote string literal.
        ...[
          `ImportDeclaration[source.value=${remote}]`,
          `ExportAllDeclaration[source.value=${remote}]`,
          `ExportNamedDeclaration[source.value=${remote}]`,
          `ImportExpression[source.type='Literal'][source.value=${remote}]`,
          `ImportExpression:not([source.type='Literal'])`,
        ].map((selector) => ({
          selector,
          message: "Imports must be local; import() takes a plain string literal only.",
        })),
      ],
    },
  },
);
