import { Button as BaseButton } from "@base-ui/react/button";
import type { ComponentProps } from "react";

const classes =
  "inline-flex min-h-8 min-w-8 max-w-full cursor-pointer items-center justify-center border border-control " +
  "bg-surface px-3 py-1 text-t1 wrap-anywhere text-text enabled:hover:underline " +
  "focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-focus " +
  "disabled:cursor-not-allowed disabled:border-dashed disabled:text-text-muted";

export function Button({ className = "", ...props }: Omit<ComponentProps<"button">, "color">) {
  return <BaseButton {...props} className={`${classes} ${className}`} />;
}
