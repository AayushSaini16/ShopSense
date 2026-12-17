import { useCallback, useEffect, useRef, useState } from "react";

import AuthContext from "./AuthContext.js";

import {
  registerUser,
  loginUser,
  logoutUser,
  logoutAllDevices,
  getCurrentUser,
  clearAccessToken,
} from "../services/authService.js";

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [sessionError, setSessionError] = useState(null);

  // Ignore responses from superseded requests.
  const requestVersion = useRef(0);

  const verifySession = useCallback(() => {
    const version = ++requestVersion.current;

    return Promise.resolve()
      .then(() => {
        if (version === requestVersion.current) {
          return getCurrentUser();
        }
      })
      .then((customer) => {
        if (version === requestVersion.current) {
          setUser(customer);
        }
      })
      .catch((error) => {
        if (version !== requestVersion.current) return;

        setUser(null);
        if (error?.status === 401) {
          clearAccessToken();
        } else {
          setSessionError("Unable to verify your session.");
        }
      })
      .finally(() => {
        if (version === requestVersion.current) {
          setLoading(false);
        }
      });
  }, []);

  // Manual retries reset the previous error and show the loading state.
  const restoreSession = useCallback(() => {
    setLoading(true);
    setSessionError(null);
    return verifySession();
  }, [verifySession]);

  // On startup, loading is already true and sessionError is already null.
  useEffect(() => {
    void verifySession();

    return () => {
      requestVersion.current += 1;
    };
  }, [verifySession]);

  async function register(userData) {
    return registerUser(userData);
  }

  async function login(credentials) {
    const version = ++requestVersion.current;
    setSessionError(null);

    try {
      await loginUser(credentials);
      const customer = await getCurrentUser();

      if (version !== requestVersion.current) {
        return null;
      }

      setUser(customer);
      return customer;
    } finally {
      if (version === requestVersion.current) {
        setLoading(false);
      }
    }
  }

  async function logout() {
    requestVersion.current += 1;

    try {
      await logoutUser();
    } finally {
      clearAccessToken();
      setUser(null);
      setSessionError(null);
      setLoading(false);
    }
  }

  async function logoutAll() {
    requestVersion.current += 1;

    try {
      await logoutAllDevices();
    } finally {
      clearAccessToken();
      setUser(null);
      setSessionError(null);
      setLoading(false);
    }
  }

  async function refreshUser() {
    const version = ++requestVersion.current;

    try {
      const customer = await getCurrentUser();

      if (version === requestVersion.current) {
        setUser(customer);
      }

      return customer;
    } catch (error) {
      if (error.status === 401 && version === requestVersion.current) {
        clearAccessToken();
        setUser(null);
      }

      throw error;
    }
  }

  const value = {
    user,
    loading,
    sessionError,
    isAuthenticated: Boolean(user),
    isAdmin: user?.role === "admin",
    login,
    register,
    logout,
    logoutAll,
    refreshUser,
    restoreSession,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export default AuthProvider;
