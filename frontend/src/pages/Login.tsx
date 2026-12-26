import { useState } from "react";
import { loginUser } from "../api/auth";

interface LoginProps {
  onLoginSuccess: () => void;
  onShowRegister: () => void;
}

function Login({ onLoginSuccess, onShowRegister }: LoginProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  async function handleSubmit(
    event: React.SyntheticEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      await loginUser({
        email,
        password,
      });

      onLoginSuccess();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Login failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <div className="login-background-shape login-shape-one" />
      <div className="login-background-shape login-shape-two" />

      <header className="login-header">
        <div className="login-brand">
          <div className="login-brand-icon">S</div>
          <span>SmartStudy</span>
        </div>

        <div className="login-header-text">
          Your personal AI learning companion
        </div>
      </header>

      <main className="login-main">
        <section className="login-card">
          <div className="login-card-icon">✦</div>

          <div className="login-heading">
            <span className="login-eyebrow">WELCOME BACK</span>
            <h1>Sign in to your account</h1>
            <p>
              Continue your learning journey with your AI-powered study
              assistant.
            </p>
          </div>

          <form className="login-form" onSubmit={handleSubmit}>
            <div className="login-field">
              <label htmlFor="email">Email address</label>

              <div className="login-input-wrapper">
                <span className="login-input-icon">✉</span>

                <input
                  id="email"
                  type="email"
                  placeholder="Enter your email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            <div className="login-field">
              <label htmlFor="password">Password</label>

              <div className="login-input-wrapper">
                <span className="login-input-icon">⌑</span>

                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete="current-password"
                  required
                />

                <button
                  type="button"
                  className="login-password-toggle"
                  onClick={() => setShowPassword((previous) => !previous)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {error && (
              <div className="login-error" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <button
              type="submit"
              className="login-submit-button"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="login-spinner" />
                  Signing in...
                </>
              ) : (
                <>
                  Sign In <span>→</span>
                </>
              )}
            </button>
          </form>

          <div className="login-divider">
            <span />
            <p>NEW TO SMARTSTUDY?</p>
            <span />
          </div>

          <button
            type="button"
            className="login-register-button"
            onClick={onShowRegister}
          >
            Create an account
          </button>

          <p className="login-security-note">
            <span>🔒</span>
            Your learning space is private and secure.
          </p>
        </section>

        <div className="login-bottom-text">
          Learn smarter. Achieve more.
        </div>
      </main>
    </div>
  );
}

export default Login;