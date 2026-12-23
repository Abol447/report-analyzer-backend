import { createContext, useContext, useEffect, useState } from 'react';
import { authApi } from '../api/auth';
import { tokenStore } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [sessionError, setSessionError] = useState('');
  useEffect(() => {
    let active = true;
    if (tokenStore.get()) {
      authApi.me().then((data) => { if (active) setUser(data); })
        .catch((error) => {
          if (active) {
            if (error.status === 401 || error.status === 403) tokenStore.clear();
            setSessionError(error.message);
          }
        }).finally(() => { if (active) setLoading(false); });
    } else setLoading(false);
    const expired = () => {
      tokenStore.clear(); setUser(null);
      setSessionError('نشست شما پایان یافته است. دوباره وارد شوید.');
    };
    window.addEventListener('session-expired', expired);
    return () => { active = false; window.removeEventListener('session-expired', expired); };
  }, []);

  async function login(credentials) {
    const session = await authApi.login(credentials);
    tokenStore.set(session.access_token);
    try { setUser(await authApi.me()); setSessionError(''); }
    catch (error) {
      if (error.status === 401 || error.status === 403) tokenStore.clear();
      throw error;
    }
  }
  async function register(data) {
    await authApi.register(data);
  }
  function logout() { tokenStore.clear(); setUser(null); }
  return <AuthContext.Provider value={{ user, loading, login, register, logout, sessionError }}>
    {children}
  </AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
