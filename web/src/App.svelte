<script>
    import Reports from "@/routes/Reports.svelte";
    import Cart from "@/routes/Cart.svelte";
    import Orders from "@/routes/Orders.svelte";
    import Restaurants from "@/routes/Restaurants.svelte";
    import Login from "@/routes/Login.svelte";
    import User from "@/routes/User.svelte";
    import Admin from "@/routes/Admin.svelte";
    import { apiCall } from "@/lib/api.js";
    import { user, userIs } from "@/lib/security.js";

    let currentPage = localStorage.getItem("token") ? "restaurants" : "login";
    let activeRestaurantId = null;

    function navigate(page, id = null) {
        if (id) activeRestaurantId = id;
        currentPage = page;
    }

    async function logout() {
        try {
            await apiCall("/auth/logout", "POST");
        } finally {
            localStorage.removeItem("token");
            localStorage.removeItem("user");
            localStorage.removeItem("roles");
            navigate("login");
        }
    }
</script>

<!-- html here -->
{#if currentPage !== "login"}
    <nav class="nav-bar">
        <span class="greeting">hello, {JSON.parse(localStorage.getItem("user") || "{}").username} ({JSON.parse(localStorage.getItem("roles") || "[]").join(", ")})</span>
        <button on:click={() => navigate("restaurants")}>Restaurants</button>

        {#if userIs("customer")}
            <button on:click={() => navigate("orders")}>My Orders</button>
            <button on:click={() => navigate("cart")}>My Cart</button>
        {/if}

        {#if userIs("restaurateur") || userIs("admin")}
            <button on:click={() => navigate("admin")}>Admin</button>
        {/if}
        {#if userIs("admin")}
            <button on:click={() => navigate("reports")}>Reports</button>
        {/if}
        <button on:click={() => navigate("user")}>Account</button>
        <button style="color: #ff5555" on:click={logout}>Logout</button>
    </nav>
{/if}

<main>
    <h1 id="top-banner">annoying frontend</h1>
    <hr />

    {#if currentPage === "login"}
        <Login on:login={() => navigate("restaurants")} />
    {:else if currentPage === "user"}
        <User />
    {:else if currentPage === "restaurants"}
        <Restaurants on:select={(e) => navigate("cart", e.detail)} />
    {:else if currentPage === "cart"}
        <Cart
            bind:restaurantId={activeRestaurantId}
            on:checkout={() => navigate("orders")}
        />
    {:else if currentPage === "orders"}
        <Orders />
    {:else if currentPage === "admin"}
        <Admin />
    {:else if currentPage === "reports"}
        <Reports />
    {/if}
</main>

<!-- css below -->
<style>
    #top-banner {
        padding-bottom: 0rem;
        text-align: center;
    }
    #separator {
        text-align: center;
        font-weight: 100;
        padding-bottom: 2rem;
    }
</style>
