export function roles() {
    return JSON.parse(localStorage.getItem("roles") || "[]");
}

export function user() {
    return JSON.parse(localStorage.getItem("user") || "{}");
}

export function userIs(role) {
    return roles().includes(role)
}

export function userCanManage() {
    return userIs("restaurateur") || userIs("admin");
}
