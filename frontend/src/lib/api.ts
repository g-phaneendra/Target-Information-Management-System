import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";

export const api = axios.create({ baseURL: BASE_URL });

function getTokens() {
  const raw = localStorage.getItem("tims_tokens");
  return raw ? JSON.parse(raw) as { access: string; refresh: string } : null;
}

function setTokens(tokens: { access: string; refresh: string } | null) {
  if (tokens) localStorage.setItem("tims_tokens", JSON.stringify(tokens));
  else localStorage.removeItem("tims_tokens");
}

api.interceptors.request.use((config) => {
  const tokens = getTokens();
  if (tokens?.access) {
    config.headers.Authorization = `Bearer ${tokens.access}`;
  }
  return config;
});

let refreshing: Promise<string | null> | null = null;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retried) {
      original._retried = true;
      const tokens = getTokens();
      if (!tokens?.refresh) {
        setTokens(null);
        window.location.href = "/login";
        return Promise.reject(error);
      }
      if (!refreshing) {
        refreshing = axios
          .post(`${BASE_URL}/auth/refresh/`, { refresh: tokens.refresh })
          .then((res) => {
            setTokens({ access: res.data.access, refresh: tokens.refresh });
            return res.data.access as string;
          })
          .catch(() => {
            setTokens(null);
            window.location.href = "/login";
            return null;
          })
          .finally(() => {
            refreshing = null;
          });
      }
      const newAccess = await refreshing;
      if (newAccess) {
        original.headers.Authorization = `Bearer ${newAccess}`;
        return api(original);
      }
    }
    return Promise.reject(error);
  }
);

export { getTokens, setTokens };
