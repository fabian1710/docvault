import { forwardRef, InputHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  hint?: string;
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, hint, id, ...props }, ref) => {
    const inputId = id ?? label?.toLowerCase().replace(/\s+/g, "-");

    return (
      <div className="flex flex-col gap-2">
        {label && (
          <label htmlFor={inputId} className="eyebrow text-ink">
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={inputId}
          className={cn(
            "w-full px-4 py-2.5",
            "bg-paper-pure border-2 border-ink",
            "font-body text-sm text-ink placeholder:text-ink-3",
            "outline-none",
            "focus:border-accent focus:ring-0",
            "transition-colors",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            error && "border-accent focus:border-accent",
            className
          )}
          {...props}
        />
        {hint && !error && (
          <p className="font-mono text-2xs text-ink-3 tracking-wide">{hint}</p>
        )}
        {error && (
          <p className="font-mono text-2xs text-accent font-semibold tracking-wide">
            {error}
          </p>
        )}
      </div>
    );
  }
);

Input.displayName = "Input";

export { Input };
