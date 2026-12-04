<script>
    import { createEventDispatcher } from "svelte";
    import { apiCall } from "../lib/api";

    const dispatch = createEventDispatcher();
    let username = "";
    let password = "";
    let isRestaurateur = false;
    let isRegistering = false;

    async function handleSubmit() {
        try {
            if (isRegistering) {
                let role = isRestaurateur ? "restaurateur" : "customer";

                await apiCall(`/users/?role=${role}`, "POST", {
                    username: username,
                    email: `${username}@test.com`,
                    password_plaintext: password,
                });
                alert("registered. logging you in");
                isRegistering = false;
                return handleSubmit();
            }

            const res = await apiCall("/auth/login", "POST", {
                username_or_email: username,
                password_plaintext: password,
            });

            localStorage.setItem("token", res.token);
            localStorage.setItem("user", JSON.stringify(res.user));
            localStorage.setItem("roles", JSON.stringify(res.roles));
            dispatch("login");
        } catch (e) {
            alert("uh oh: " + e.message);
        }
    }
</script>

<div class="login-box">
    <h2 id="login-header">{isRegistering ? "register" : "login"}</h2>

    {#if !isRegistering}
        <p id="password-hint">psst! the passwords for the representative users are all "password"</p>
    {/if}

    <input type="text" bind:value={username} placeholder="username here" />
    <input type="password" bind:value={password} placeholder="password here" />

    {#if isRegistering}
        <input id="restaurateur-checkbox" type="checkbox" bind:checked={isRestaurateur} />
        <label for="restaurateur-checkbox">I own restaurants</label>
    {/if}

    <button on:click={handleSubmit}>
        {isRegistering ? "register" : "login"}
    </button>

    <p
        class="help-text"
        style="cursor:pointer;"
        on:click={() => (isRegistering = !isRegistering)}
    >
        {isRegistering
            ? "registered already? log in please."
            : "no account? click here to make a new one."}
    </p>
</div>

<style>
    .login-box h2 {
        text-align: left;
    }
    .help-text {
        font-size: 0.9rem;
        cursor: pointer;
    }
    #password-hint {
        text-align: center;
        font-size: 0.8rem;
    }

    input[type="checkbox"] {
        display: inline;
        width: auto;
    }

    button {
        display: block;
    }
</style>
