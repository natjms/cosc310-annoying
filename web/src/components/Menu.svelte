<script>
    import { onMount, createEventDispatcher } from "svelte";
    import { user, userIs, userCanManage } from "@/lib/security";
    import { apiCall } from "@/lib/api";
    import MiniForm from "@/components/MiniForm.svelte";
    const { menuId, includeInactive } = $props();

    let menu = $state(null);
    let restaurant = $state(null);
    let menuItems = $state([]);
    let loading = $state(true);
    let error = "";

    let userOwnsRestaurant = $derived(
        restaurant && (restaurant.owner_id == user().id || userIs("admin"))
    );

    onMount(() => {
        loadData();
    });

    async function loadData() {
        try {
            menu = await apiCall(`/menus/${menuId}`)
            restaurant = await apiCall(`/restaurants/${menu.restaurant_id}`);
            menuItems = await apiCall(`/menu-items/?menu=${menu.id}&include_inactive=${Boolean(includeInactive)}`)
            loading = false;
        } catch (e) {
            error = e.detail;
        }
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

    async function toggleMenuItemActive(menuItemId, current) {
        await apiCall(`/menu-items/${menuItemId}`, "PATCH", {
                is_active: !current
            });
        loadData();
    }

    async function toggleMenuActive() {
        await apiCall(`/menus/${menu.id}/${menu.is_active ? "deactivate" : "activate"}`, "POST");
        loadData();
    }

    async function addMenuItem(data) {
        await apiCall(`/menu-items/?menu=${menu.id}`, "POST", data);
        loadData();
    }

    function updateMenuItemFactory(menuItemId) {
        return async function(data) {
            await apiCall(`/menu-items/${menuItemId}`, "PATCH", {
                name: data.name,
                price: Number(data.price)
            });
            loadData();
        }
    }

    function updateMenuFactory(menuId) {
        return async function(data) {
            await apiCall(`/menus/${menuId}`, "PATCH", {
                name: data.name,
            });
            loadData();
        }
    }

</script>

<div>
    {#if !loading}
        <p class={!menu.is_active && "inactive"}> <strong>{menu.name}</strong> </p>

        {#if userCanManage()}
            <button on:click={toggleMenuActive}>
                {menu.is_active ? "deactivate" : "activate"}
            </button>
            <MiniForm
                name="update menu"
                callback={updateMenuFactory(menuId)}
                inputs={[
                    {
                        name: "name",
                        placeholder: "name",
                        required: true,
                        type: "text",
                    }
                ]}/>
            <MiniForm
                name="add menu item"
                callback={addMenuItem}
                inputs={[
                    {
                        name: "name",
                        placeholder: "name",
                        type: "text",
                        required: true,
                    },
                    {
                        name: "price",
                        placeholder: "price",
                        type: "number",
                        required: true,
                    }
                ]} />
        {/if}
    {/if}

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
                    {#if userOwnsRestaurant}
                        <button
                            id="btn-deactivate-{item.id}"
                            on:click|stopPropagation={() =>
                                toggleMenuItemActive(item.id, item.is_active)}
                        >
                            { item.is_active ? "deactivate" : "activate" }
                        </button>
                    {/if}
                </div>
                {#if userOwnsRestaurant} 
                    <MiniForm
                        name="update menu item"
                        callback={updateMenuItemFactory(item.id)}
                        inputs={[
                            {
                                name: "name",
                                placeholder: "name",
                                type: "text",
                                required: true,
                            },
                            {
                                name: "price",
                                placeholder: "price",
                                type: "number",
                                required: true,
                            },
                        ]} />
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
        color: red;
    }
</style>
