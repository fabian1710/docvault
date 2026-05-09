import { forwardRef, TextareaHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

export interface TextareaProps
  extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  hint?: string;
}

const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, label, error, hint, id, ...props }, ref) => {
    const inputId = id ?? label?.toLowerCase().replace(/\s+/g, "-");

    return (
      <div className="flex flex-col gap-2">
        {label && (
          <label htmlFor={inputId} className="eyebrow text-ink">
            {label}
          </label>
        )}
        <textarea
          ref={ref}
          id={inputId}
          className={cn(
            "w-full px-4 py-3",
            "bg-paper-pure border-2 border-ink",
            "font-body text-sm text-ink placeholder:text-ink-3",
            "outline-none resize-y",
            "focus:border-accent",
            "transition-colors leading-relaxed",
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

Textarea.displayName = "Textarea";

export { Textarea };
