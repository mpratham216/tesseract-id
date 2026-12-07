import { defineConfig } from "@hey-api/openapi-ts";

// ADR-0005 D4: the console's client comes from the platform contract and is never hand-edited.
export default defineConfig({
  input: "../contracts/api/platform.yaml",
  output: "src/api/generated",
});
