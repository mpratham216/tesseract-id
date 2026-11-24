import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "storybook-static", "tests/config/controls"] },
  { linterOptions: { noInlineConfig: true } }, // QA comment "eslint not installed" reads as a directive
  js.configs.recommended,
  ...tseslint.configs.recommended,
  reactHooks.configs.flat.recommended,
  {
    files: ["**/*.{ts,tsx}"],
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']",
          message: "Untrusted text renders as text only.",
        },
        { selector: "ImportDeclaration[source.value=/^https?:/]", message: "No remote imports." },
        { selector: "ImportExpression[source.value=/^https?:/]", message: "No remote imports." },
      ],
    },
  },
);
