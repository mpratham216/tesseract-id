// Lint control: `pnpm exec eslint --no-ignore` on this file MUST report an error.
export function Bad({ html }: { html: string }) {
  return <div dangerouslySetInnerHTML={{ __html: html }} />;
}
