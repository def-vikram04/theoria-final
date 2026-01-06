import React, { useState, useEffect } from "react";
import "./Profile.css";

const Profile = () => {
  // Dummy user info
  const [user, setUser] = useState({
    name: "Sanjay G V",
    email: "sanjaygv@example.com",
    totalSentences: 24,
    detectionAccuracy: "92%",
  });

  // Theme toggle state (syncs a class to body for demo themes)
  const [darkTheme, setDarkTheme] = useState(true);

  useEffect(() => {
    if (darkTheme) {
      document.documentElement.classList.remove('light-theme');
      document.documentElement.classList.add('dark-theme');
    } else {
      document.documentElement.classList.remove('dark-theme');
      document.documentElement.classList.add('light-theme');
    }
  }, [darkTheme]);

  const handleThemeToggle = () => setDarkTheme((s) => !s);

  return (
    <div className="profile-bg">
      <div className="profile-container">
        <div className="profile-navbar">
          <div className="navbar-logo">Theoria</div>
        </div>

        <div className="profile-content">
          <aside className="profile-sidebar">
            <div className="profile-card">
              <img
                src="https://cdn-icons-png.flaticon.com/512/3135/3135715.png"
                alt="Profile"
                className="profile-pic"
              />
              <h3>{user.name}</h3>
              <p>{user.email}</p>
            </div>

            <div className="profile-card">
              <h3>Activity Summary</h3>
              <p><strong>Total Sentences Analyzed:</strong> {user.totalSentences}</p>
              <p><strong>Detection Accuracy:</strong> {user.detectionAccuracy}</p>
            </div>

            <div className="profile-card">
              <h3>Theme</h3>
              <button className="theme-btn" onClick={handleThemeToggle}>
                {darkTheme ? "Dark Theme" : "Light Theme"}
              </button>
            </div>
          </aside>

          <main className="profile-main">
            <div className="profile-card profile-info">
              <h3>Personal Info</h3>
              <p><strong>Name:</strong> {user.name}</p>
              <p><strong>Email:</strong> {user.email}</p>
              <p style={{marginTop:12}}><em>Update profile details in account settings.</em></p>
            </div>

            <div className="profile-card">
              <h3>Recent Activity</h3>
              <p className="no-data">No recent activity to show.</p>
            </div>
          </main>
        </div>
      </div>
    </div>
  );
};

export default Profile;
