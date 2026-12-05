<script>
    import { onMount, createEventDispatcher } from "svelte";
    import { apiCall } from "@/lib/api";
    import { userIs } from "@/lib/security";
    import Menu from "@/components/Menu.svelte";

    const dispatch = createEventDispatcher();
    let restaurants = [];
    let error = "";
    let searchQuery = "";
    let expandedRestaurantId = null;
    let loadingMenu = false;
    let menusCache = {};

    $: loadRestaurants(searchQuery);

    async function loadRestaurants(query = "") {
        try {
            if (query && query.trim() !== "") {
                restaurants = await apiCall(
                    `/restaurants/search?query=${encodeURIComponent(query)}`,
                );
            } else {
                restaurants = await apiCall("/restaurants/");
            }
            error = "";
        } catch (e) {
            error = e.message;
        }
    }

    async function toggleRestaurant(restaurantId) {
        if (expandedRestaurantId == restaurantId) {
            expandedRestaurantId = null;
            return;
        }

        expandedRestaurantId = restaurantId;

        if (!menusCache[restaurantId]) {
            loadingMenu = true;
            try {
                const menus = await apiCall(
                    `/menus/?restaurant=${restaurantId}`,
                );

                if (menus && menus.length > 0) {
                    menusCache[restaurantId] = menus;
                } else {
                    menusCache[restaurantId] = null;
                }
            } catch (e) {
                console.error(":C menu didn't load", e);
            } finally {
                loadingMenu = false;
            }
        }
    }

    async function addToCart(restaurantId, menuItemId) {
        try {
            // Activate this restaurant's cart,
            await apiCall(
                `/carts/activate?restaurant_id=${restaurantId}`,
                "POST",
            );

            await apiCall("/carts/add", "POST", {
                menu_item_id: menuItemId,
                quantity: 1,
            });

            const btn = document.getElementById(`btn-${menuItemId}`);
            if (btn) {
                btn.innerText = "added";
                setTimeout(() => (btn.innerText = "+ Add"), 1000);
            }
        } catch (e) {
            alert(":c adding to cart failed: " + e.message);
        }
    }
</script>

<h2>restaurants</h2>
{#if error}<p>ERROR!!!!!</p>{/if}

<input
    type="text"
    bind:value={searchQuery}
    placeholder="search for your favourite restaurant"
/>

<div class="restaurant-list">
    {#each restaurants as restaurant}
        <div class="restaurant-card">
            <div
                class="restaurant-header"
                on:click={() => toggleRestaurant(restaurant.id)}
            >
                <h3>{restaurant.name}</h3>
                <span class="expand-icon">
                    {expandedRestaurantId === restaurant.id ? "^" : "v"}
                </span>
            </div>

            {#if expandedRestaurantId === restaurant.id}
                <div class="restaurant-body">
                    {#if loadingMenu}
                        <p>loading....</p>
                    {:else if !menusCache[restaurant.id]}
                        <p>no menu available.</p>
                    {:else}
                        {#each menusCache[restaurant.id] as menu}
                            <Menu
                                menuId={menu.id}
                                on:select={(e) => dispatch("select", e.detail)}
                            />
                        {/each}
                    {/if}
                </div>
            {/if}
        </div>
    {/each}
</div>
