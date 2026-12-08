import DockNavbar from "./DockNavbar";
import Footer from "./Footer";
import ThemeToggle from "../common/ThemeToggle";

export default function PageLayout({ children }) {
  return (
    <div className="flex min-h-screen flex-col">
      <DockNavbar />
      <ThemeToggle />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  );
}