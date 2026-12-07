import type { Meta, StoryObj } from "@storybook/react-vite";
import { expect, spyOn, waitFor } from "storybook/test";
import { EchoPage } from "./EchoPage";

const meta = { component: EchoPage } satisfies Meta<typeof EchoPage>;
export default meta;

// Raw JSON text: 1e999 parses to Infinity, which JSON.stringify cannot write.
const malformed = [
  '"x"',
  "1",
  "null",
  "[1]",
  '{"user":"1"}',
  '{"user":{}}',
  '{"user":null}',
  '{"user":1e999}',
];

export const MalformedReply: StoryObj<typeof meta> = {
  play: async ({ canvas, userEvent }) => {
    const fetch = spyOn(globalThis, "fetch");
    await userEvent.upload(canvas.getByLabelText(/snapshot file/i), new File(["{}"], "s.json"));
    for (const counts of malformed) {
      fetch.mockResolvedValueOnce(
        new Response(`{"irVersion":"0.1","counts":${counts}}`, {
          headers: { "Content-Type": "application/json" },
        }),
      );
      await userEvent.click(canvas.getByRole("button", { name: "Send" }));
      await waitFor(() => expect(canvas.getByRole("status"), counts).toHaveTextContent("Could not get"));
      await expect(canvas.queryByRole("table")).toBeNull();
    }
  },
};
