import { useAuth } from "../context/auth-context";

export function DashboardPage() {
  const { user, logout } = useAuth();

  return (
    <div className="app-shell">
      <header className="topbar">
        <span className="brand-mark">TimiScope</span>
        <div className="topbar-actions">
          <span className="user-pill">
            {user?.username} · {user?.role}
          </span>
          <button type="button" onClick={logout} className="btn-secondary">
            Sign out
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <div className="status-card">
          <h2>Authenticated session active</h2>
          <p>
            Signed in as <strong>{user?.email}</strong>. Ready to mount the
            Timișoara map workspace here.
          </p>
        </div>
      </main>
    </div>
  );
}