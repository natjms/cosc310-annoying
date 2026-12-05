<script>
    import MiniForm from "@/components/MiniForm.svelte";
    import { user } from "@/lib/security.js";
    import { apiCall } from "@/lib/api.js";

    let u = $state(user());

    async function updateAccount(data) {
        await apiCall(`/users/${user().id}`, "PATCH", {
            username: data.username,
            email: data.email,
            password_plaintext: data.password_plaintext,
            delivery_address: {
                street: data.street,
                city: data.city,
                postal_code: data.postal_code
            },
        });

        localStorage.setItem("user", JSON.stringify(
            await apiCall(`/users/${user().id}`)
        ));

        u = user();
    }

    async function deactivateAccount() {
        const shouldDeactivate = confirm("are you sure you want to deactivate your account? you will no longer be able to log in");
        if (shouldDeactivate) {
            try {
                await apiCall(`/users/${u.id}`, "DELETE");
                localStorage.removeItem("token");
                localStorage.removeItem("user");
                localStorage.removeItem("roles");
                alert("your account has been deactivated. You will now be logged out");
                window.location.href = "/";
            } catch (e) {
                alert("an error occured: ${e.detail}");
            }
        }
    }
</script>

<div>
    <h2> { u.username } </h2>
    <button style="color: red" on:click={deactivateAccount}>
        deactivate account
    </button>
    <p> <strong>email:</strong> {u.email} </p>
    <p> <strong>street:</strong> {u?.delivery_address?.street} </p>
    <p> <strong>city:</strong> {u?.delivery_address?.city} </p>
    <p> <strong>postal code:</strong> {u?.delivery_address?.postal_code} </p>

    <MiniForm
        name="update account"
        callback={updateAccount}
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
        ]} />
</div>
