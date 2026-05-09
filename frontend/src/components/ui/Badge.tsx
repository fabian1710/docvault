import { HTMLAttributes } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  [
    "inline-flex items-center gap-1.5",
    "font-mono text-2xs font-medium tracking-ultra uppercase",
    "border-2 border-ink",
    "px-2 py-0.5",
  ],
  {
    variants: {
      variant: {
        default: "bg-paper-pure text-ink",
        ink: "bg-ink text-paper-pure",
        accent: "bg-accent text-paper-pure border-ink",
        slate: "bg-slate text-paper-pure",
        outline: "bg-transparent text-ink",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}

export { Badge, badgeVariants };
