import { useState } from "react";
import { isAuthenticated, logoutUser } from "./api/auth";

import AppLayout from "./components/AppLayout";

import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Chat from "./pages/Chat";
import Login from "./pages/Login";
import Register from "./pages/Register";
import StudyTools from "./pages/StudyTools";
import Flashcards from "./pages/Flashcards";
import Quiz from "./pages/Quiz";

type Page =
  | "login"
  | "register"
  | "dashboard"
  | "documents"
  | "chat"
  | "study"
  | "flashcards"
  | "quiz";

function App() {
  const [page, setPage] = useState<Page>(
    isAuthenticated() ? "dashboard" : "login",
  );

  function handleLogout() {
    logoutUser();
    setPage("login");
  }

  // Authentication pages do not use the application navigation.
  if (page === "login") {
    return (
      <Login
        onLoginSuccess={() => setPage("dashboard")}
        onShowRegister={() => setPage("register")}
      />
    );
  }

  if (page === "register") {
    return (
      <Register
        onRegisterSuccess={() => setPage("login")}
        onShowLogin={() => setPage("login")}
      />
    );
  }

  // Main application pages share the same navigation layout.
  return (
    <AppLayout
      currentPage={page}
      onNavigate={setPage}
      onLogout={handleLogout}
    >
      {page === "dashboard" && (
        <Dashboard
          onLogout={handleLogout}
          setPage={setPage}
        />
      )}

      {page === "documents" && (
        <Documents onBack={() => setPage("dashboard")} />
      )}

      {page === "chat" && (
        <Chat onBack={() => setPage("dashboard")} />
      )}

      {page === "study" && (
        <StudyTools onBack={() => setPage("dashboard")} />
      )}

      {page === "flashcards" && (
        <Flashcards onBack={() => setPage("dashboard")} />
      )}

      {page === "quiz" && (
        <Quiz onBack={() => setPage("dashboard")} />
      )}
    </AppLayout>
  );
}

export default App;