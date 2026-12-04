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
    alert("Your session has expired. Try logging out and logging back in");
  }

  if (!response.ok) {
    const body = await response.json();
    let message = "";
    if (response.status === 422) {
      for (let field_error of body.detail) {
          message += `${field_error.msg} `;
      }
    } else {
      message = body.detail;
    }

    let error = new Error(message);
    error.status = response.status;
    throw error;
  }

  if (response.status == 204) {
    return null;
  }

  return response.json();
}
