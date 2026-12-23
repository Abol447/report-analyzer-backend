const key = 'report-token';

export const tokenStore = {
  get() {
    const saved = localStorage.getItem(key);
    if (saved) return saved;
    const legacy = sessionStorage.getItem(key);
    if (legacy) {
      localStorage.setItem(key, legacy);
      sessionStorage.removeItem(key);
    }
    return legacy;
  },
  set(token) {
    localStorage.setItem(key, token);
    sessionStorage.removeItem(key);
  },
  clear() {
    localStorage.removeItem(key);
    sessionStorage.removeItem(key);
  },
};
