// Lint control: MUST be a lint error.
export const A = ({ s }) => <div {...{ "dangerouslySetInnerHTML": { __html: s } }} />;
