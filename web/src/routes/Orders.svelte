<script>
    import { onMount, onDestroy } from "svelte";
    import { apiCall } from "../lib/api";

    const ACTIVE_STAGES = [
        "placed",
        "confirmed",
        "preparing",
        "ready",
        "out_for_delivery",
        "delivered",
    ];
    const LABELS = {
        placed: "placed",
        confirmed: "confirmed",
        preparing: "preparing",
        ready: "ready",
        out_for_delivery: "out for delivery",
        delivered: "delivered",
        cancelled: "cancelled",
    };

    let orders = [];
    let error = "";
    let loading = true;
    let timer;

    function prettify(order) {
        return {
            ...order,
            resolvedItems: Object.values(order.items).map((item) => ({
                ...item,
                name: item.name_at_order_time,
                subtotal: item.price_at_order_time * item.quantity,
            })),
            stageIndex: ACTIVE_STAGES.indexOf(order.status),
            canBeCancelled:
                order.status === "placed" || order.status === "confirmed",
        };
    }

    async function loadOrders() {
        try {
            const raw = await apiCall("/orders/");
            error = "";
            orders = raw.map(prettify);
        } catch (e) {
            error = e.message;
        } finally {
            loading = false;
        }
    }

    async function cancelOrder(id) {
        if (!confirm("cancel this order?")) return;
        try {
            await apiCall(`/orders/${id}/cancel`, "POST");
            await loadOrders();
        } catch (e) {
            alert("cancel failed :C  " + e.message);
        }
    }

    onMount(() => {
        loadOrders();
        timer = setInterval(loadOrders, 5000);
    });
    onDestroy(() => clearInterval(timer));
</script>

<h2>order history</h2>

{#if loading}
    <p>loading orders...</p>
{:else if error}
    <p>{error}</p>
{:else if orders.length === 0}
    <p>go order something first :p</p>
{:else}
    {#each orders as order}
        <div class="restaurant-card">
            <p>order id: {order.id}</p>
            <p>status: {LABELS[order.status]}</p>
            {#if order.status === "cancelled"}
                <p class="cancelled">✕ cancelled</p>
            {:else}
                <div class="timeline">
                    {#each ACTIVE_STAGES.filter((s) => s !== "cancelled") as stage, i}
                        <div
                            class="stage"
                            class:done={i < order.stageIndex}
                            class:current={i === order.stageIndex}
                        >
                            <span class="dot"></span>
                            <span class="stage-label">{LABELS[stage]}</span>
                        </div>
                    {/each}
                </div>
            {/if}
            {#if order.delivery_address}
                <p>deliver: {order.delivery_address.street}</p>
            {/if}

            <ul>
                {#each order.resolvedItems as item}
                    <li>
                        {item.name} (x{item.quantity} - ${item.subtotal.toFixed(
                            2,
                        )}
                    </li>
                {/each}
            </ul>
            <p>total: ${order.total_price.toFixed(2)}</p>

            {#if order.canBeCancelled}
                <button onclick={() => cancelOrder(order.id)}>
                    cancel order
                </button>
            {/if}

            <details>
                <summary>status hist </summary>
                <ul>
                    {#each order.status_history as h}
                        <li>{LABELS[h.status]}</li>
                    {/each}
                </ul>
            </details>
        </div>
    {/each}
{/if}
