<script>
    import { onMount } from "svelte";
    import { apiCall } from "../lib/api";
    import { user } from "../lib/security";

    let composite = $state(null);
    let restaurants = $state([]);
    let selectedReport = $state(null);
    let error = $state("");
    let loading = $state(true);

    onMount(async () => {
        try {
            composite = await apiCall("/reports/all");
            const allRestaurants = await apiCall("/restaurants/");
            restaurants
                ? allRestaurants
                : allRestaurants.filter((rst) => rst.owner_id === user().id);
        } catch (e) {
            error = e.message;
        } finally {
            loading = false;
        }
    });

    async function selectRestaurant(restaurantId) {
        try {
            selectedReport = await apiCall(`/reports/${restaurantId}`);
        } catch (e) {
            alert(e.message);
        }
    }

    function fmtMoney(cash) {
        return cash?.toFixed(2) ?? "0.00";
    }
    function fmtPercent(pct) {
        return ((pct ?? 0) * 100).toFixed(1) + "%";
    }
</script>

<!-- html here -->
<h2>Reports</h2>
{#if loading}
    <p>loading reports... please wait warmly.</p>
{:else if error}
    <p style="color:red">{error}</p>
{:else}
    <!-- composite reports section below -->
    {#if composite}
        <div class="restaurant-card">
            <h3>{composite.report_title}</h3>
            <div class="stats">
                <div>total orders: {composite.total_order_count}</div>
                <div>
                    confirmed revenue: ${fmtMoney(composite.total_revenue_done)}
                </div>
                <div>
                    in progress revenue: ${fmtMoney(composite.total_revenue_ok)}
                </div>
                <div>
                    average order value: ${fmtMoney(
                        composite.average_order_value,
                    )}
                </div>
                <div>delivery rate: {fmtPercent(composite.delivery_rate)}</div>
                <div>
                    cancellation rate: {fmtPercent(composite.cancellation_rate)}
                </div>
            </div>

            <details>
                <summary>stats breakdown</summary>
                <ul>
                    <li>pending: {composite.order_count_pending}</li>
                    <li>in progress: {composite.order_count_wip}</li>
                    <li>delivered: {composite.order_count_done}</li>
                    <li>cancelled: {composite.order_count_cancelled}</li>
                </ul>
            </details>
        </div>
    {/if}

    <!-- restaurant selector section below -->
    <h3>individual restaurant reports</h3>
    <div>
        {#each restaurants as r}
            <button onclick={() => selectRestaurant(r.id)}>{r.name}</button>
        {/each}
    </div>
    <!--
    <!-- selected report section below -->
    {#if selectedReport}
        <div class="restaurant-card">
            <h3>{selectedReport.report_title}</h3>
            <div class="stats">
                <div>total orders{selectedReport.total_order_count}</div>
                <div>revenue${fmtMoney(selectedReport.total_revenue_done)}</div>
                <div>
                    average val${fmtMoney(selectedReport.average_order_value)}
                </div>
                <div>
                    delivery rate{fmtPercent(selectedReport.delivery_rate)}
                </div>
            </div>
            <h4>most ordered restaurant items</h4>
            {#if selectedReport.most_ordered_items?.length > 0}
                <table>
                    <thead>
                        <tr>
                            <th>Item</th>
                            <th>Quantity</th> <th>Revenue</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each selectedReport.most_ordered_items as item}<tr>
                                <td>{item.name}</td>
                                <td>{item.total_quantity}</td>
                                <td>${fmtMoney(item.total_revenue)}</td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {:else}
                <p>delivered orders dont exist yet...</p>
            {/if}
        </div>
    {/if}
{/if}
--><!-- css here -->
<stye> </stye>
