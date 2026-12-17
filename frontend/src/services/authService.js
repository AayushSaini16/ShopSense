import { apiRequest } from "./api.js";


// Store access token in memory

let accessToken = null;


// Shared refresh request

let refreshPromise = null;


// Track changes to authentication state

let sessionVersion = 0;


// Read access token

export function getAccessToken() {

  return accessToken;

}


// Clear locally stored access token

export function clearAccessToken() {

  sessionVersion += 1;

  accessToken = null;

}


// Serialize cookie-changing authentication requests

async function withSessionLock(callback) {

  if (
    typeof navigator !== "undefined" &&
    navigator.locks
  ) {

    return navigator.locks.request(
      "shopsense-auth-session",
      callback
    );

  }

  return callback();

}


// Register a new customer

export function registerUser(userData) {

  return apiRequest("/auth/register", {
    method: "POST",
    credentials: "include",
    body: JSON.stringify(userData),
  });

}


// Login customer

export async function loginUser(credentials) {

  const version = ++sessionVersion;

  return withSessionLock(async () => {

    const response = await apiRequest(
      "/auth/login",
      {
        method: "POST",
        credentials: "include",
        body: JSON.stringify(credentials),
      }
    );

    if (version !== sessionVersion) {

      throw new Error(
        "Authentication request superseded."
      );

    }

    accessToken = response.access_token;

    return response;

  });

}


// Refresh access token

export function refreshAccessToken() {

  if (refreshPromise) {

    return refreshPromise;

  }

  const version = sessionVersion;

  refreshPromise = withSessionLock(async () => {

    if (version !== sessionVersion) {

      throw new Error(
        "Session changed during refresh."
      );

    }

    const response = await apiRequest(
      "/auth/refresh",
      {
        method: "POST",
        credentials: "include",
      }
    );

    if (version !== sessionVersion) {

      throw new Error(
        "Session changed during refresh."
      );

    }

    accessToken = response.access_token;

    return accessToken;

  })
    .catch((error) => {

      if (
        version === sessionVersion &&
        error.status === 401
      ) {

        accessToken = null;

      }

      throw error;

    })
    .finally(() => {

      refreshPromise = null;

    });

  return refreshPromise;

}


// Send authenticated API requests

export async function authenticatedRequest(
  endpoint,
  options = {}
) {

  const version = sessionVersion;

  let token = accessToken;

  if (!token) {

    token = await refreshAccessToken();

  }

  async function sendRequest(currentToken) {

    const headers = new Headers(
      options.headers
    );

    headers.set(
      "Authorization",
      `Bearer ${currentToken}`
    );

    return apiRequest(endpoint, {
      ...options,
      headers,
      credentials: "include",
    });

  }

  try {

    return await sendRequest(token);

  } catch (error) {

    if (
      error.status !== 401 ||
      version !== sessionVersion
    ) {

      throw error;

    }

    // Another request may have already refreshed the token

    const newToken =
      accessToken && accessToken !== token
        ? accessToken
        : await refreshAccessToken();

    if (version !== sessionVersion) {

      throw error;

    }

    // Retry the original request only once

    return sendRequest(newToken);

  }

}


// Retrieve authenticated customer

export function getCurrentUser() {

  return authenticatedRequest("/auth/me");

}


// Retrieve active sessions

export function getActiveSessions() {

  return authenticatedRequest("/auth/sessions");

}


// Logout from current device

export async function logoutUser() {

  clearAccessToken();

  return withSessionLock(() =>
    apiRequest("/auth/logout", {
      method: "POST",
      credentials: "include",
    })
  );

}


// Logout from all devices

export async function logoutAllDevices() {

  try {

    return await authenticatedRequest(
      "/auth/logout-all",
      {
        method: "POST",
      }
    );

  } finally {

    clearAccessToken();

  }

}