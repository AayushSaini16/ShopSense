const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api/v1"
).replace(/\/+$/, "");


export class ApiError extends Error {
  constructor(message, status, details = null) {
    super(message);

    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}


export async function apiRequest(
  endpoint,
  options = {}
) {

  const url = `${API_BASE_URL}${endpoint}`;

  const headers = new Headers(options.headers);

  headers.set("Accept", "application/json");

  if (
    options.body &&
    typeof options.body === "string" &&
    !headers.has("Content-Type")
  ) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {

    const message =
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed with status ${response.status}`;

    throw new ApiError(
      message,
      response.status,
      data?.detail
    );
  }

  return data;
}