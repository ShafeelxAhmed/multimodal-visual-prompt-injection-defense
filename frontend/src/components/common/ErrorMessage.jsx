import { MdErrorOutline } from "react-icons/md";

export default function ErrorMessage({ message, className = "" }) {
  return (
    <div
      role="alert"
      className={`flex items-start gap-2.5 rounded-lg border border-danger/20 bg-danger-subtle p-3 text-sm text-danger ${className}`}
    >
      <MdErrorOutline className="mt-0.5 h-4 w-4 shrink-0" />
      <span>{message}</span>
    </div>
  );
}