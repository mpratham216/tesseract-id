import type { Meta, StoryObj } from "@storybook/react-vite";
import { Button } from "./button";

const meta = {
  title: "UI/Button",
  component: Button,
  args: { children: "Copy for the ticket" },
} satisfies Meta<typeof Button>;
export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};
export const Disabled: Story = { args: { disabled: true } };
export const Focus: Story = {
  play: ({ canvasElement }) => canvasElement.querySelector("button")!.focus(),
};
export const Compact: Story = {
  decorators: [
    (Story) => (
      <div data-density="compact">
        <Story />
      </div>
    ),
  ],
};
export const LongText: Story = {
  args: { children: "Copy the whole summary of this change for the ticket, with every evidence id it names" },
};
