import { useState } from "react";
import { registerUser } from "../api/auth";

interface RegisterProps {
  onRegisterSuccess: () => void;
  onShowLogin: () => void;
}

function Register({
  onRegisterSuccess,
  onShowLogin,
}: RegisterProps) {
  const [fullName, setFullName] = useState("");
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
      await registerUser({
        full_name: fullName,
        email,
        password,
      });

      onRegisterSuccess();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Registration failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="register-page">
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

      <main className="register-main">
        <section className="register-card">
          <div className="register-card-icon">✦</div>

          <div className="register-heading">
            <span className="login-eyebrow">
              GET STARTED
            </span>

            <h1>Create your account</h1>

            <p>
              Join SmartStudy and make your learning experience
              smarter, easier, and more effective.
            </p>
          </div>

          <form className="register-form" onSubmit={handleSubmit}>
            <div className="register-field">
              <label htmlFor="full-name">
                Full name
              </label>

              <div className="register-input-wrapper">
                <span className="register-input-icon">♙</span>

                <input
                  id="full-name"
                  type="text"
                  placeholder="Enter your full name"
                  value={fullName}
                  onChange={(event) =>
                    setFullName(event.target.value)
                  }
                  autoComplete="name"
                  required
                />
              </div>
            </div>

            <div className="register-field">
              <label htmlFor="register-email">
                Email address
              </label>

              <div className="register-input-wrapper">
                <span className="register-input-icon">✉</span>

                <input
                  id="register-email"
                  type="email"
                  placeholder="Enter your email"
                  value={email}
                  onChange={(event) =>
                    setEmail(event.target.value)
                  }
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            <div className="register-field">
              <label htmlFor="register-password">
                Password
              </label>

              <div className="register-input-wrapper">
                <span className="register-input-icon">⌑</span>

                <input
                  id="register-password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Create a password"
                  value={password}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                  autoComplete="new-password"
                  required
                />

                <button
                  type="button"
                  className="register-password-toggle"
                  onClick={() =>
                    setShowPassword((previous) => !previous)
                  }
                  aria-label={
                    showPassword ? "Hide password" : "Show password"
                  }
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {error && (
              <div className="register-error" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <button
              type="submit"
              className="register-submit-button"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="register-spinner" />
                  Creating account...
                </>
              ) : (
                <>
                  Create Account <span>→</span>
                </>
              )}
            </button>
          </form>

          <div className="register-divider">
            <span />
            <p>ALREADY A MEMBER?</p>
            <span />
          </div>

          <button
            type="button"
            className="register-login-button"
            onClick={onShowLogin}
          >
            Sign in to your account
          </button>

          <p className="register-security-note">
            <span>🔒</span>
            Your learning space is private and secure.
          </p>
        </section>

        <div className="register-bottom-text">
          Start learning smarter today.
        </div>
      </main>
    </div>
  );
}

export default Register;