import { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";

interface DividerProps extends HTMLAttributes<HTMLDivElement> {
  label?: string;
}

function Divider({ label, className, ...props }: DividerProps) {
  if (label) {
    return (
      <div className={cn("flex items-center gap-4", className)} {...props}>
        <div className="flex-1 border-t-2 border-ink" />
        <span className="eyebrow text-ink-2 px-1">{label}</span>
        <div className="flex-1 border-t-2 border-ink" />
      </div>
    );
  }

  return (
    <div className={cn("border-t-2 border-ink", className)} {...props} />
  );
}

export { Divider };
