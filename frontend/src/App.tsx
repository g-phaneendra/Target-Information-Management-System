import { Navigate, Route, Routes, Link, useNavigate } from "react-router-dom";
import { useAuth } from "./lib/auth";
import { LoginPage } from "./features/auth/LoginPage";
import { AchievementForm } from "./features/achievements/AchievementForm";
import { AchievementList } from "./features/achievements/AchievementList";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="p-6 text-sm text-ink/60">Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function Nav() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  if (!user) return null;
  return (
    <nav className="flex items-center justify-between px-6 py-3 border-b bg-white/70">
      <div className="flex items-center gap-4 text-sm">
        <span className="font-semibold">TIMS</span>
        <Link to="/" className="text-accent">Submit Achievement</Link>
        <Link to="/achievements" className="text-accent">All Submissions</Link>
      </div>
      <div className="flex items-center gap-3 text-sm text-ink/60">
        <span>{user.name} · {user.role}</span>
        <button
          onClick={() => { logout(); navigate("/login"); }}
          className="text-warn"
        >
          Log out
        </button>
      </div>
    </nav>
  );
}

function App() {
  return (
    <div className="min-h-screen">
      <Nav />
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<ProtectedRoute><AchievementForm /></ProtectedRoute>} />
        <Route path="/achievements" element={<ProtectedRoute><AchievementList /></ProtectedRoute>} />
      </Routes>
    </div>
  );
}

export default App;
