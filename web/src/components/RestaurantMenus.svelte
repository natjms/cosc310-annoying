<script>
    import { onMount } from "svelte";
    import Menu from "@/components/Menu.svelte";

    const { restaurantId } = $props();
    let restaurant
    let error = $state("");
    let loading = $state(true);
    
    onMount(() => {
        loadRestaurant()
            .then(() => loadMenus())
            .catch(e => error = e.detail)
            .finally(() => loading = false);
    });

    async function loadRestaurant() {
        restaurant = await apiCall(`/restaurants/${restaurant_id}`);
    }
</script>

<div>
    {#if loading}
        <p>loading...</p>
    {:else}
        {#each}
        
        {/each}

    {/if}
</div>
