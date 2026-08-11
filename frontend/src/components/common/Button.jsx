import { Link } from "react-router-dom";

const baseClasses =
  "inline-flex items-center justify-center gap-2 rounded-full font-medium " +
  "transition-all duration-300 focus:outline-none focus-visible:ring-2 " +
  "focus-visible:ring-primary/30 focus-visible:ring-offset-1 " +
  "disabled:cursor-not-allowed disabled:opacity-50";

const variantClasses = {
  primary:
    "bg-primary text-white hover:bg-primary-hover shadow-sm hover:shadow-soft hover:-translate-y-0.5",
  secondary:
    "bg-surface text-content border border-border hover:border-border-strong " +
    "hover:bg-background",
  ghost:
    "bg-transparent text-primary hover:bg-primary-subtle",
  danger:
    "bg-danger text-white hover:bg-danger/90 shadow-sm",
};

const sizeClasses = {
  md: "h-11 px-5 text-sm",
  lg: "h-12 px-7 text-[15px]",
  sm: "h-9 px-4 text-sm",
};

export default function Button({
  children,
  onClick,
  type = "button",
  to,
  variant = "primary",
  size = "md",
  className = "",
  disabled = false,
}) {
  const classes = [
    baseClasses,
    variantClasses[variant],
    sizeClasses[size],
    className,
  ].join(" ");

  if (to) {
    return (
      <Link to={to} className={classes}>
        {children}
      </Link>
    );
  }

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={classes}
    >
      {children}
    </button>
  );
}