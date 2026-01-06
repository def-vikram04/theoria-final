import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FaUserCircle } from "react-icons/fa";
import "./Landing.css";

const Landing = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  // Default user credentials (demo)
  const defaultUser = {
    email: "user@theoria.com",
    password: "123",
  };

  const handleLogin = (e) => {
    e.preventDefault();
    if (email === defaultUser.email && password === defaultUser.password) {
      navigate("/home/dashboard");
    } else {
      setError("Invalid email or password");
    }
  };

  // Quick demo access (fills demo creds and navigates)
  const handleDemo = () => {
    setEmail(defaultUser.email);
    setPassword(defaultUser.password);
    navigate("/home/dashboard");
  };

  return (
    <div className="landing-bg">
      <header className="landing-navbar">
        <div className="navbar-left">
          <Link to="/" className="navbar-logo">Theoria</Link>
        </div>

        <div className="navbar-right">
          <Link to="/about" className="nav-link">About</Link>
          <Link to="/signup" className="nav-cta">Sign Up</Link>
          <FaUserCircle size={28} className="nav-icon" title="Profile" />
        </div>
      </header>

      <main className="landing-content">
        <section className="landing-left">
          <h1 className="hero-title">Detect bias. Improve clarity.</h1>
          <p className="hero-sub">Theoria analyzes text for framing, authority, emotion and more — then gives clear suggestions to rephrase for fairness and balance.</p>

          <ul className="features">
            <li>Fast, explainable bias detection</li>
            <li>Actionable rephrasing suggestions</li>
            <li>Visual results and history</li>
          </ul>

          <div className="hero-ctas">
            <button className="btn-primary" onClick={handleDemo}>Try Demo</button>
            <Link to="/about" className="btn-secondary">Learn More</Link>
          </div>
        </section>

        <aside className="landing-right">
          <div className="card">
            <h2>Sign in</h2>
            <p className="muted">Use the demo credentials or sign up for a full account.</p>
            <form className="landing-form" onSubmit={handleLogin}>
              <label className="sr-only">Email</label>
              <input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                aria-label="Email"
              />

              <label className="sr-only">Password</label>
              <input
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                aria-label="Password"
              />

              <button type="submit" className="btn-login">Sign In</button>

              {error && <div className="error">{error}</div>}
            </form>

            <div className="card-footer">
              <button className="btn-link" onClick={handleDemo}>Continue as Demo</button>
              <span> · </span>
              <Link to="/signup" className="btn-link">Create account</Link>
            </div>
          </div>
        </aside>
      </main>
    </div>
  );
};

export default Landing;
