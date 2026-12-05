<script>
    import { onMount, createEventDispatcher } from "svelte";
    import { apiCall } from "../lib/api";
    import { user } from "../lib/security";

    export let restaurantId = null;
    const dispatch = createEventDispatcher();

    let cartsToDisplay = [];
    let error = "";
    let loading = true;
    let restaurantName = "";

    let address = null;
    let editingAddress = false;
    let addrForm = { street: "", city: "", postal_code: "" };

    async function loadAddress() {
        try {
            const uid = await apiCall(`/users/${user().id}`);
            address = uid.delivery_address;
            if (address) addrForm = { ...address };
        } catch (e) {
            // do nothing lol
        }
    }

    async function saveAddress() {
        try {
            await apiCall(`/users/${user().id}`, "PATCH", {
                delivery_address: { ...addrForm },
            });
            address = { ...addrForm };
            editingAddress = false;
        } catch (e) {
            alert(":C address save failed " + e.message);
        }
    }

    async function resolveCartItems(cart) {
        let itemsWithDetails = [];
        let total = 0;

        for (const item of Object.values(cart.items)) {
            try {
                const menuItem = await apiCall(
                    `/menu-items/${item.menu_item_id}?menu=${item.menu_id}`,
                );
                itemsWithDetails.push({
                    ...item,
                    name: menuItem.name,
                    subtotal: menuItem.price * item.quantity,
                });
                total += menuItem.price * item.quantity;
            } catch (e) {
                console.error("uh oh couldnt fetch item details", e);
                itemsWithDetails.push({
                    ...item,
                    name: "unknown item",
                    price: 0,
                    subtotal: 0,
                });
            }
        }
        return { ...cart, resolvedItems: itemsWithDetails, totalPrice: total };
    }

    async function loadCart() {
        loading = true;
        error = "";
        restaurantName = "";
        try {
            const active_cart = await apiCall("/carts/");
            if (Object.keys(active_cart.items).length > 0) {
                const resolved = await resolveCartItems(active_cart);
                cartsToDisplay = [resolved];
                try {
                    const rs = await apiCall(
                        `/restaurants/${active_cart.restaurant_id}`,
                    );
                    restaurantName = rs.name;
                } catch (e) {
                    // do nothing
                }
            } else {
                cartsToDisplay = [];
            }
        } catch (e) {
            if (e.status === 404) {
                error = "shop somewhere first.";
            } else {
                error = e.message;
            }
        } finally {
            loading = false;
        }
    }

    async function checkout(cartId) {
        try {
            const cartToCheckout = cartsToDisplay.find((c) => c.id === cartId);
            await apiCall("/fulfillment/checkout", "POST");
            alert("order placed successfully!");
            cartsToDisplay = cartsToDisplay.filter((c) => c.id !== cartId);
            dispatch("checkout");
        } catch (e) {
            alert("uh oh checkout failed: " + e.message);
        }
    }

    async function removeItem(restaurantId, itemId) {
        try {
            await apiCall(`/carts/${itemId}`, "DELETE");
            await loadCart();
        } catch (e) {
            alert("uh oh removing items failed: " + e.message);
        }
    }

    async function updateQuantity(itemId, newQuantity) {
        if (newQuantity <= 0) return removeItem(itemId);
        try {
            await apiCall(`/carts/${itemId}`, "PATCH", {
                quantity: newQuantity,
            });
            await loadCart();
        } catch (e) {
            alert(e.message);
        }
    }
    onMount(() => {
        loadCart();
        loadAddress();
    });
</script>

<h2>
    {#if restaurantName}
        your cart at {restaurantName}
    {:else}
        your carts
    {/if}
</h2>
{#if loading}
    <p>loading.... time keeps marching forwards...</p>
{:else if error}
    <p>{error}</p>
{:else if cartsToDisplay.length === 0}<p>feeling hungry yet?</p>
{:else}
    <div class="restaurant-card">
        <h3>delivery address</h3>
        {#if address}
            <p>{address.street},{address.city},{address.postal_code}</p>
        {:else}
            <p>no address set! go to your profile please.</p>
        {/if}
    </div>

    {#each cartsToDisplay as cart}
        <div class="restaurant-card">
            <ul>
                {#each cart.resolvedItems as item}
                    <li>
                        <span>item id: {item.name} (x{item.quantity})</span>
                        <span>${item.subtotal.toFixed(2)}</span>
                        <button
                            onclick={() =>
                                updateQuantity(
                                    item.menu_item_id,
                                    item.quantity - 1,
                                )}
                        >
                            −
                        </button>
                        <span>{item.quantity}</span>
                        <button
                            onclick={() =>
                                updateQuantity(
                                    item.menu_item_id,
                                    item.quantity + 1,
                                )}
                        >
                            +
                        </button>
                        <button onclick={() => removeItem(item.menu_item_id)}>
                            remove
                        </button>
                    </li>
                {/each}
            </ul>
            <p>total: ${cart.totalPrice.toFixed(2)}</p>
            <button
                class="primary"
                style="width:100%; margin-top:1rem;"
                onclick={() => checkout(cart.id)}
            >
                checkout the above cart?
            </button>
        </div>
    {/each}
{/if}
