import type { Meta, StoryObj } from "@storybook/react-vite";
import { VerdictBadge } from "./verdict-badge";

const meta = { title: "UI/VerdictBadge", component: VerdictBadge } satisfies Meta<typeof VerdictBadge>;
export default meta;
type Story = StoryObj<typeof meta>;

export const Pass: Story = { args: { verdict: "PASS" } };
export const Fail: Story = { args: { verdict: "FAIL" } };
export const Risk: Story = { args: { verdict: "RISK" } };
export const Unknown: Story = { args: { verdict: "not-a-verdict" } };
