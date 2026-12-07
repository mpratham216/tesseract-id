import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

// esquery regexes cannot contain "/" or "\", so they are written \x2f and \x5c.
// Remote: leading blank, http(s):, data:, protocol-relative, or backslash (UNC).
const remote = String.raw`/^(\s|https?:|data:|\x2f\x2f|\x5c)/i`;
const sink = String.raw`/^(innerHTML|outerHTML|insertAdjacentHTML|dangerouslySetInnerHTML|[sS][rR][cC][dD][oO][cC])$/`;

// Raw colours: hex, colour functions and Tailwind palette classes in any string; CSS named colours under
// colour-bearing style keys and attributes. Components use the tokens in src/styles/tokens.css.
const hex = String.raw`#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])`;
const colourFunction = String.raw`\b(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(`;
const palette = String.raw`\b(bg|text|border|outline|ring|fill|stroke|from|via|to|decoration|accent|caret|divide|shadow|placeholder)(-[trblxyse])?-(white|black|(slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3})\b`;
const names = `
  aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown
  burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan
  darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred
  darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink
  deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold
  goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush
  lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey
  lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow
  lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen
  mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin
  navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise
  palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue
  saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow
  springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen`;
const named = String.raw`(?<![\w-])(${names.trim().split(/\s+/).join("|")})(?![\w-])`;
const colourKey = "/colou?r|background|border|outline|fill|stroke|shadow/i";
const colourRules = [
  ...[hex, colourFunction, palette].flatMap((re) => [
    `Literal[value=/${re}/i]`,
    `TemplateElement[value.raw=/${re}/i]`,
  ]),
  `Property[key.name=${colourKey}] Literal[value=/${named}/i]`,
  `Property[key.name=${colourKey}] TemplateElement[value.raw=/${named}/i]`,
  `JSXAttribute[name.name=${colourKey}] > Literal[value=/${named}/i]`,
].map((selector) => ({ selector, message: "Raw colour: components use the colour tokens only." }));

const config = tseslint.config(
  { ignores: ["dist", "storybook-static", "tests/config/controls", "src/api/generated"] },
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

// A later entry replaces the whole rule list, so the components entry repeats the shared bans.
const shared = config.at(-1).rules["no-restricted-syntax"];

export default [
  ...config,
  {
    files: ["src/components/**/*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}"],
    rules: { "no-restricted-syntax": [...shared, ...colourRules] },
  },
];
