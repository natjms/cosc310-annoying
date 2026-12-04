<script>
    const {inputs, name, callback} = $props();
    let data = $state({});
    let error_message = $state("");

    async function handleSubmit(e) {
        e.preventDefault();
        console.info(callback);

        try {
            await callback(data);
        } catch (error) {
            error_message = error.message;
        }
    }

    function handleChangeFactory(name) {
        return function(e) {
            error_message = "";
            data[name] = e.target.value;
        }
    }
</script>

<details>
    <summary> {name} </summary>

    <div>
        <form action="#">
            {#if error_message !== ""}
                <p> { error_message } </p>
            {/if}

            {#each inputs as input}
                <input
                    type={input.type}
                    placeholder={input.placeholder}
                    required={input.required ? "required" : ""}
                    bind:value={data[input.name]}
                    on:change={handleChangeFactory(input.name)}
                    name={input.name} />
            {/each}

            <button on:click={handleSubmit}>
                submit
            </button>
        </form>
    </div>
</details>

<style>
    form {
        margin-top: 0.5em;
        border: 2px dotted grey;
        padding: 0.5em;
    }
    input {
        padding: 0.5em;
        margin-bottom: 0.5em;
        width: 200px;
        max-width: 100%;
        display: block;
    }

    input[type="submit"] {
        width: auto;
    }

    input:last-child {
        margin-bottom: 0;
    }
</style>
