<script>
    import { createEventDispatcher } from "svelte";
    import { apiCall } from "@/lib/api";
    import MiniForm from "@/components/MiniForm.svelte";

    const dispatch = createEventDispatcher();
    let username = "";
    let password = "";
    let isRestaurateur = false;
    let isRegistering = false;

    async function handleSubmit() {
        try {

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

    async function register(data) {
        let role = data.isRestaurateur ? "restaurateur" : "customer";

        await apiCall(`/users/?role=${role}`, "POST", {
            username: data.username,
            email: data.email,
            password_plaintext: data.password_plaintext,
            delivery_address: {
                street: data.street,
                city: data.city,
                postal_code: data.postal_code,
            },
        });
        alert("registered. you can now log in");
    }
</script>

<div class="login-box">
    <h2 id="login-header">login</h2>

    <p id="password-hint">psst! the passwords for the representative users are all "password"</p>

    <input type="text" bind:value={username} placeholder="username here" />
    <input type="password" bind:value={password} placeholder="password here" />

    <button on:click={handleSubmit}>
        login
    </button>

    <MiniForm
        name="no account? click here to register"
        callback={register}
        inputs={[
            {
                name: "username",
                placeholder: "username",
                type: "text",
                required: true,
            },
            {
                name: "email",
                placeholder: "email",
                type: "email",
                required: true,
            },
            {
                name: "password_plaintext",
                placeholder: "password",
                type: "password",
                required: true,
            },
            {
                name: "street",
                placeholder: "street address",
                type: "text",
                required: true,
            },
            {
                name: "city",
                placeholder: "city",
                type: "text",
                required: true,
            },
            {
                name: "postal_code",
                placeholder: "postal code",
                type: "text",
                required: true,
            },
            {
                name: "isRestaurateur",
                label: "I own restaurants",
                type: "checkbox",
            }
        ]} />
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
