// import { useEffect, useState } from "react";
// import { getCurrentUser } from "../api/auth";

type Page =
  | "login"
  | "register"
  | "dashboard"
  | "documents"
  | "chat"
  | "study"
  | "flashcards"
  | "quiz";

interface DashboardProps {
  onLogout: () => void;
  setPage: (page: Page) => void;
}

function Dashboard({ onLogout, setPage }: DashboardProps) {
  // const [userId, setUserId] = useState("");
  // const [error, setError] = useState("");

  // useEffect(() => {
  //   async function loadUser() {
  //     try {
  //       const user = await getCurrentUser();
  //       setUserId(user.user_id);
  //     } catch (err) {
  //       setError(
  //         err instanceof Error
  //           ? err.message
  //           : "Unable to load user information.",
  //       );
  //     }
  //   }

  //   loadUser();
  // }, []);

  const features = [
    {
      icon: "📚",
      title: "My Documents",
      description: "Upload, manage and organize your study materials.",
      action: "Open Documents",
      page: "documents" as Page,
      color: "blue",
    },
    {
      icon: "🤖",
      title: "AI Study Chat",
      description: "Ask questions and get answers from your documents.",
      action: "Start Studying",
      page: "chat" as Page,
      color: "purple",
    },
    {
      icon: "📝",
      title: "Summary & Notes",
      description: "Generate summaries and revision notes automatically.",
      action: "Create Notes",
      page: "study" as Page,
      color: "green",
    },
    {
      icon: "🗂️",
      title: "Flashcards",
      description: "Practice active recall with AI-generated flashcards.",
      action: "Study Flashcards",
      page: "flashcards" as Page,
      color: "orange",
    },
    {
      icon: "🎯",
      title: "Practice Quiz",
      description: "Test your knowledge with personalized quizzes.",
      action: "Take a Quiz",
      page: "quiz" as Page,
      color: "pink",
    },
  ];

  return (
    <div className="dashboard-page">
      {/* Top navigation */}

      <header className="dashboard-header">
        <div className="dashboard-brand">
          <div className="brand-icon">S</div>
          <div>
            <h2>Smart Study</h2>
            <span>Assistant</span>
          </div>
        </div>

        <div className="dashboard-header-actions">
          <span className="dashboard-user-label">
            <span className="user-avatar">U</span>
            My Account
          </span>

          <button
            type="button"
            className="logout-button"
            onClick={onLogout}
          >
            Logout
          </button>
        </div>
      </header>

      {/* Main dashboard */}

      <main className="dashboard-content">
        <section className="welcome-section">
          <div>
            <p className="section-eyebrow">YOUR LEARNING SPACE</p>

            <h1>Welcome to Smart Study Assistant 👋</h1>

            <p className="welcome-description">
              Everything you need to learn smarter, organize your
              materials, and prepare with confidence.
            </p>

            {/* {userId && (
              <p className="dashboard-user-id">
                Account ID: {userId}
              </p>
            )} */}
          </div>

          <div className="welcome-illustration">
            <span>📖</span>
            <span>💡</span>
            <span>🎓</span>
          </div>
        </section>

        {/* {error && (
          <p className="dashboard-error" role="alert">
            {error}
          </p>
        )} */}

        {/* Feature cards */}

        <section className="dashboard-features">
          <div className="section-heading">
            <div>
              <p className="section-eyebrow">YOUR TOOLS</p>
              <h2>Explore your study tools</h2>
            </div>
          </div>

          <div className="feature-grid">
            {features.map((feature) => (
              <article
                className="feature-card"
                key={feature.page}
              >
                <div
                  className={`feature-icon ${feature.color}`}
                >
                  {feature.icon}
                </div>

                <h3>{feature.title}</h3>

                <p>{feature.description}</p>

                <button
                  type="button"
                  className="feature-button"
                  onClick={() => setPage(feature.page)}
                >
                  {feature.action}
                  <span aria-hidden="true"> →</span>
                </button>
              </article>
            ))}
          </div>
        </section>

        {/* Quick start */}

        <section className="quick-start-section">
          <div>
            <p className="section-eyebrow">GET STARTED</p>
            <h2>Ready to start learning?</h2>
            <p>
              Upload your study materials and let AI help you
              understand them.
            </p>
          </div>

          <button
            type="button"
            className="primary-button"
            onClick={() => setPage("documents")}
          >
            Upload Study Material
            <span aria-hidden="true"> →</span>
          </button>
        </section>

        <footer className="dashboard-footer">
          Smart Study Assistant · Learn smarter, every day.
        </footer>
      </main>
    </div>
  );
}

export default Dashboard;