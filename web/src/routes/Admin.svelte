<script>
    import { onMount } from "svelte";
    import { apiCall } from "@/lib/api";
    import { userIs, userCanManage, user } from "@/lib/security";
    import MiniForm from "@/components/MiniForm.svelte";
    import Menu from "@/components/Menu.svelte";

    let restaurants = $state([]);
    let restaurantMenus = $state({});
    let message = "";

    onMount(() => {
        if (userCanManage()) {
            loadData();
        }
    });

    async function loadData() {
        try {
            const allRestaurants = await apiCall("/restaurants/?include_inactive=true");
            if (userIs("admin")) {
                restaurants = allRestaurants;
            } else if (userIs("restaurateur")) {
                restaurants = allRestaurants.filter(
                    (r) => r.owner_id === user().id,
                );
            } else {
                restaurants = [];
            }

            for (let restaurant of restaurants) {
                restaurantMenus[restaurant.id] = await apiCall(
                    `/menus/?restaurant=${restaurant.id}&include_inactive=true`
                );
            }
        } catch (e) {
            message = "uh oh " + e.message;
        }
    }

    async function createRestaurant(data) {
        try {
            await apiCall("/restaurants/", "POST", {
                name: data.name,
                address: data.address,
                owner_id: user().id,
            });
            message = "restaurant created";
            loadData();
        } catch (e) {
            message = "uh oh" + e.message;
        }
    }

    function updateRestaurant(restaurantId) {
        return async function(data) {
            await apiCall(`/restaurants/${restaurantId}`, "PATCH", {
                name: data.name,
                address: data.address,
            });
            loadData();
        }
    }

    function createMenu(restaurantId) {
        return async function(data) {
            await apiCall(`/menus/`, "POST", {
                restaurant_id: restaurantId,
                name: data.name,
            });
            loadData();
        }
    }

    function toggleRestaurantActive(restaurant) {
        return async function () {
            await apiCall(`/restaurants/${restaurant.id}/${restaurant.is_active ? "deactivate" : "activate"}`, "POST");
            // Force-rerender the menus
            restaurantMenus[restaurant.id] = [];
            loadData();
        }
    }

    async function addMenuItem(menuId, restaurantId) {
        const name = prompt("Item name:");
        const price = prompt("Item price:");
        if (!name || !price) return;

        try {
            await apiCall(`/menu-items/?menu=${menuId}`, "POST", {
                name: name,
                price: parseFloat(price),
            });
            message = "item added.";
            const menus = await apiCall(`/menus/?restaurant=${restaurantId}`);
            menusCache[restaurantId] = menus || [];
        } catch (e) {
            alert("uh oh  :" + e.message);
        }
    }
    async function deleteMenuItem(menuId, itemId, restaurantId) {
        if (!confirm("delete this item?")) return;
        try {
            await apiCall(`/menu-items/${itemId}?menu=${menuId}`, "DELETE");
            message = "item deleted.";
            const menus = await apiCall(`/menus/?restaurant=${restaurantId}`);
            menusCache[restaurantId] = menus || [];
        } catch (e) {
            alert("uh oh... :" + e.message);
        }
    }
</script>

<h2>admin panel</h2>
<p>welcome, {user().username}.</p>

{#if userIs("admin")}
    <p>global admins can do anything</p>
{:else if userIs("restaurateur")}
    <p>restaurant manager can manage their own restaurants</p>
{:else}<p>you are a customer. focus on the food instead?</p>
{/if}

{#if userIs("restaurateur") || userIs("admin")}
    <div class="management-section">
        <h2>your restaurants</h2>

        <MiniForm
            name="create a new restaurant"
            callback={createRestaurant}
            inputs={[
                {
                    name: "name",
                    type: "text",
                    placeholder: "name",
                    required: true,
                },
                {
                    name: "address",
                    type: "text",
                    placeholder: "address",
                    required: true,
                },
            ]} />

        {#each restaurants as r}
            <details class="card">
                <summary><h3 class={!r.is_active && "inactive"}>{r.name}</h3></summary>

                <p><strong>Address:</strong> {r.address}</p>

                <button on:click={toggleRestaurantActive(r)}>
                    {r.is_active ? "deactivate" : "activate"}
                </button>

                <MiniForm
                    name="update restaurant"
                    callback={updateRestaurant(r.id)}
                    inputs={[
                        {
                            name: "name",
                            type: "text",
                            placeholder: "name",
                            required: true,
                        },
                        {
                            name: "address",
                            type: "text",
                            placeholder: "address",
                            required: true,
                        },
                    ]} />

                <MiniForm
                    name="create menu"
                    callback={createMenu(r.id)}
                    inputs={[
                        {
                            name: "name",
                            placeholder: "name",
                            type: "text",
                            required: true,
                        }
                    ]} />

                {#each restaurantMenus[r.id] as menu}
                    <Menu menuId={menu.id} includeInactive={true} restaurant={r} />
                {/each}

            </details>
        {/each}
    </div>
{/if}
{#if message}<p>{message}</p>{/if}

<style>
    summary > h3 {
        display: inline;
    }

    details {
        margin-bottom: 1em;
        padding: 1em;
    }

    details[open] {
        border: 2px dotted grey;
    }

    .inactive {
        color: red;
    }
</style>
