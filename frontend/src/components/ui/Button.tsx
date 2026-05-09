import { forwardRef, ButtonHTMLAttributes } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  [
    "inline-flex items-center justify-center gap-2",
    "font-body text-sm font-medium",
    "border-2 border-ink",
    "press-effect cursor-pointer",
    "disabled:opacity-40 disabled:cursor-not-allowed disabled:transform-none",
    "transition-colors",
  ],
  {
    variants: {
      variant: {
        // Filled black — the primary CTA
        primary: [
          "bg-ink text-paper-pure",
          "shadow-brutal",
          "hover:bg-[#1a1a1a]",
        ],
        // White card with border — secondary
        secondary: [
          "bg-paper-pure text-ink",
          "shadow-brutal",
          "hover:bg-paper-alt",
        ],
        // Coral accent
        accent: [
          "bg-accent text-paper-pure",
          "shadow-brutal",
          "hover:bg-accent-light",
        ],
        // Slate (muted blue) — tertiary
        slate: [
          "bg-slate text-paper-pure",
          "shadow-brutal",
          "hover:bg-slate-light",
        ],
        // No border, no shadow — utility
        ghost: [
          "bg-transparent text-ink border-transparent shadow-none",
          "hover:bg-paper-alt hover:border-ink",
        ],
      },
      size: {
        sm: "px-3 py-1.5 text-xs",
        md: "px-5 py-2.5",
        lg: "px-7 py-3.5 text-base",
        icon: "p-2.5 w-10 h-10",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  }
);

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(buttonVariants({ variant, size }), className)}
        {...props}
      />
    );
  }
);

Button.displayName = "Button";

export { Button, buttonVariants };
