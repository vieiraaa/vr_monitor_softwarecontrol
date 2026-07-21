"use client";

import clsx from "clsx";
import { HTMLAttributes, ReactNode } from "react";

interface GlassCardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  hover?: boolean;
}

export function GlassCard({ children, className, hover = false, ...props }: GlassCardProps) {
  return (
    <div
      className={clsx("glass-card p-6", hover && "glass-card-hover cursor-pointer", className)}
      {...props}
    >
      {children}
    </div>
  );
}
