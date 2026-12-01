// `pnpm test:stories`: every story, in real Chromium, in both themes, with axe.
import { storybookTest } from "@storybook/addon-vitest/vitest-plugin";
import { playwright } from "@vitest/browser-playwright";
import { defineConfig, mergeConfig } from "vitest/config";
import viteConfig from "./vite.config";

export default mergeConfig(
  viteConfig,
  defineConfig({
    test: {
      projects: (["light", "dark"] as const).map((colorScheme) => ({
        extends: true,
        plugins: [storybookTest({ configDir: ".storybook" })],
        test: {
          name: colorScheme,
          browser: {
            enabled: true,
            headless: true,
            provider: playwright({ contextOptions: { colorScheme } }),
            instances: [{ browser: "chromium" }],
          },
        },
      })),
    },
  }),
);
