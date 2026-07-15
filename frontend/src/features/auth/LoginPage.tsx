import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../lib/auth";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(email, password);
      navigate("/");
    } catch (err: any) {
      if (err?.response?.status === 429) {
        setError("Too many failed attempts. Try again in a few minutes.");
      } else {
        setError("Incorrect email or password.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSubmit} className="w-full max-w-sm p-6 border rounded bg-white/70">
        <h1 className="text-xl font-semibold mb-1">TIMS</h1>
        <p className="text-sm text-ink/60 mb-6">Target Information Management System</p>

        {error && <div className="mb-4 p-2 text-sm text-warn border border-warn bg-warn/10 rounded">{error}</div>}

        <label className="text-xs text-ink/50">Email</label>
        <input
          type="email" value={email} onChange={(e) => setEmail(e.target.value)}
          required className="w-full border rounded px-2 py-2 text-sm mb-4"
        />

        <label className="text-xs text-ink/50">Password</label>
        <input
          type="password" value={password} onChange={(e) => setPassword(e.target.value)}
          required className="w-full border rounded px-2 py-2 text-sm mb-6"
        />

        <button type="submit" disabled={loading} className="w-full py-2 rounded bg-accent text-white font-medium disabled:opacity-50">
          {loading ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </div>
  );
}
