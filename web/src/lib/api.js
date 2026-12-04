const API_URL = "/api";

/**
 * @param {string} endpoint
 * @param {string} [method='GET']
 * @param {any} [body=null]
 * @returns {Promise<any>}
 */

export async function apiCall(endpoint, method = "GET", body = null) {
  const headers = { "Content-Type": "application/json" };
  const token = localStorage.getItem("token");

  if (token) {
    headers["x-token"] = token;
  }

  const options = { method, headers };
  if (body) {
    options.body = JSON.stringify(body);
  }

  const response = await fetch(`${API_URL}${endpoint}`, options);

  if (response.status == 401) {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    localStorage.removeItem("roles");
    throw new Error((await response.json()).detail);
  }

  if (!response.ok) {
    let error = new Error((await response.json()).detail);
    error.status = response.status;
    throw error;
  }

  if (response.status == 204) {
    return null;
  }

  return response.json();
}
