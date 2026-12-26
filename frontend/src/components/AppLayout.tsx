import type { ReactNode } from "react";

type Page =
  | "dashboard"
  | "documents"
  | "chat"
  | "study"
  | "flashcards"
  | "quiz";

interface AppLayoutProps {
  children: ReactNode;
  currentPage: Page;
  onNavigate: (page: Page) => void;
  onLogout: () => void;
}

const navigationItems: {
  page: Page;
  icon: string;
  label: string;
}[] = [
  { page: "dashboard", icon: "🏠", label: "Dashboard" },
  { page: "documents", icon: "📚", label: "My Documents" },
  { page: "chat", icon: "🤖", label: "AI Study Chat" },
  { page: "study", icon: "📝", label: "Summary & Notes" },
  { page: "flashcards", icon: "🗂️", label: "Flashcards" },
  { page: "quiz", icon: "🎯", label: "Practice Quiz" },
];

function AppLayout({
  children,
  currentPage,
  onNavigate,
  onLogout,
}: AppLayoutProps) {
  return (
    <div className="app-layout">
      <aside className="app-sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">S</div>
          <div>
            <h2>Smart Study</h2>
            <span>Assistant</span>
          </div>
        </div>

        <nav className="sidebar-navigation" aria-label="Main navigation">
          <p className="sidebar-label">MENU</p>

          {navigationItems.map((item) => (
            <button
              key={item.page}
              type="button"
              className={`sidebar-link ${
                currentPage === item.page ? "active" : ""
              }`}
              onClick={() => onNavigate(item.page)}
              aria-current={
                currentPage === item.page ? "page" : undefined
              }
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <button
            type="button"
            className="sidebar-link logout-link"
            onClick={onLogout}
          >
            <span className="sidebar-link-icon">🚪</span>
            <span>Logout</span>
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="app-topbar">
          <div>
            <p className="topbar-eyebrow">SMART STUDY ASSISTANT</p>
            <h2>
              {navigationItems.find(
                (item) => item.page === currentPage,
              )?.label}
            </h2>
          </div>

          <div className="topbar-account">
            <span className="user-avatar">U</span>
            <span>My Account</span>
          </div>
        </header>

        <main className="app-main-content">{children}</main>
      </div>
    </div>
  );
}

export default AppLayout;