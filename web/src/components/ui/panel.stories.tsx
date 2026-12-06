import type { Meta, StoryObj } from "@storybook/react-vite";
import { Panel } from "./panel";

const meta = {
  title: "UI/Panel",
  component: Panel,
  args: { title: "Limits", children: <p>What we could not model exactly.</p> },
} satisfies Meta<typeof Panel>;
export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};
export const Empty: Story = { args: { children: undefined } };
export const LongText: Story = {
  args: {
    title: "What we could not model exactly, and which sign-ins that leaves without an answer",
    children: <p>{"Sample-identifier-without-any-break-".repeat(4)}</p>,
  },
};
