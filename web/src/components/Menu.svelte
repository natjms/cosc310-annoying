<script>
    import { onMount, createEventDispatcher } from "svelte";
    import { user, userIs, userCanManage } from "@/lib/security";
    import { apiCall } from "@/lib/api";
    const { menu, includeInactive } = $props();

    let restaurant = $state(null);
    let menuItems = $state([]);
    let loading = $state(true);
    let error = "";

    let userOwnsRestaurant = $derived(
        restaurant && (restaurant.owner_id == user().id || userIs("admin"))
    );

    onMount(() => {
        loadRestaurant()
            .then(() => loadMenuItems())
            .then(() => loading = false);
    });

    async function loadMenuItems() {
        menuItems = await apiCall(`/menu-items/?menu=${menu.id}&include_inactive=${Boolean(includeInactive)}`)
            .catch(e => {
                error = e.detail;
            });
    }

    async function loadRestaurant() {
        restaurant = await apiCall(`/restaurants/${menu.restaurant_id}`);
    }

    async function addToCart(menuItemId) {
        try {
            // Activate this restaurant's cart,
            await apiCall(
                `/carts/activate?restaurant_id=${menu.restaurant_id}`,
                "POST",
                {
                    "menu_item_id": menuItemId,
                    "quantity": 1,
                }
            );

            await apiCall(
                "/carts/add",
                "POST",
                {
                    "menu_item_id": menuItemId,
                    "quantity": 1,
                }
            );

            const btn = document.getElementById(`btn-${menuItemId}`);
            if (btn) {
                btn.innerText = "added";
                setTimeout(() => (btn.innerText = "+ Add"), 1000);
            }
        } catch (e) {
            alert(":c adding to cart failed: " + e.message);
        }
    }

    async function deactivateMenuItem(menuItemId) {
        await apiCall(`/menu-items/${menuItemId}`, "DELETE")
            .catch(e => {
                error = e.detail;
            });
        loadMenuItems();
    }

</script>

<div>
    <ul>
        {#each menuItems as item}
            <li>
                <div class="menu-item-row {!item.is_active && 'inactive'}">
                    <span>
                        {item.name} - ${item.price.toFixed(2)}
                    </span>
                    {#if userIs("customer")}
                        <button
                            id="btn-{item.id}"
                            on:click|stopPropagation={() =>
                                addToCart(item.id)}
                        >
                            + Add
                        </button>
                    {/if}
                </div>
                {#if userCanManage()}
                    <button
                        id="btn-update-{item.id}"
                        on:click|stopPropagation={() =>
                            updateMenuItem(item.id)}
                    >
                        update
                    </button>
                    <button
                        id="btn-deactivate-{item.id}"
                        on:click|stopPropagation={() =>
                            deactivateMenuItem(item.id)}
                    >
                        { item.is_active ? "deactivate" : "activate" }
                    </button>
                {/if}
            </li>
        {/each}
    </ul>
    {#if userIs("customer")}
        <button
            class="primary"
            style="width:100%; margin-top:1rem;"
            on:click|stopPropagation={() =>
                dispatch("select", restaurant.id)}
        >
            go to cart/checkout
        </button>
    {/if}
</div>

<style>
    ul {
        list-style: none;
    }
    li {
        border-bottom: 1px solid var(--border);
    }
    .menu-item-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem 0;
    }
    .menu-item-row:nth-last-child {
        border-bottom: none;
    }
    .btn-add {
        padding: 0.4rem 0.8rem;
        font-size: 0.9rem;
    }

    .inactive {
        color: grey;
    }
</style>
