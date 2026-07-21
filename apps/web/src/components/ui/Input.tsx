"use client";

import clsx from "clsx";
import { InputHTMLAttributes, SelectHTMLAttributes, forwardRef } from "react";

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={clsx(
        "ease-standard rounded-md border border-[var(--border-glass)] bg-transparent px-3 py-2 text-sm text-text-primary outline-none transition-colors duration-150 placeholder:text-text-tertiary focus:border-info",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";

export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, ...props }, ref) => (
    <select
      ref={ref}
      className={clsx(
        "ease-standard rounded-md border border-[var(--border-glass)] bg-transparent px-3 py-2 text-sm text-text-primary outline-none transition-colors duration-150 focus:border-info",
        className
      )}
      {...props}
    />
  )
);
Select.displayName = "Select";
