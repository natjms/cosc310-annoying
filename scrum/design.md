# Design Document

## Data Flow Diagrams

These diagrams are not exhaustive and 100% correct. They should be used to help us during implementation.

![Customer Order Data Flow Diagram](media/order-data-flow-diagram.png)

![Restaurateur Manages Restaurant Data Flow Diagram](media/restaurant-data-flow-diagram.png)

![Restaurateur Manages Menu Data Flow Diagram](media/menu-data-flow-diagram.png)

## Data Flow Diagrams

These diagrams are not exhaustive and 100% correct. They should be used to help us during implementation.

![Customer Order Data Flow Diagram](media/order-data-flow-diagram.png)

![Restaurateur Manages Restaurant Data Flow Diagram](media/restaurant-data-flow-diagram.png)

![Restaurateur Manages Menu Data Flow Diagram](media/menu-data-flow-diagram.png)

## URL Design

All endpoints will return 500 if an unhandled exception is raised in the backend. For simplicity, they are not documented on each endpoint.

```
/api
    /restaurants
        POST
            Summary: create a restaurant.
            Headers: authorization.
            Body: PostRestaurantRequest.
            Responses:
                201: the restaurant is created and returned.
                401: the authorization token is missing or expired.
                403: the user is not a restaurateur.
                422: the PostRestaurantRequest is malformed.
        GET
            Summary: get a list of restaurants that have the query within their name. If no query is passed, return all restaurants.
            Parameters: query (optional str).
            Responses:
                200: a (potentially empty) list of restaurants matching the query is returned.
                422: query is malformed.
        /{id}
            GET
                Summary: get a restaurant by ID.
                Responses:
                    200: the restaurant is returned.
                    404: a restaurant with that ID does not exist.
            PATCH
                Summary: update a restaurant by ID.
                Headers: authorization.
                Body: PatchRestaurantRequest.
                Responses:
                    200: the restaurant is updated and returned.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a restaurant with that ID does not exist.
                    422: the PatchRestaurantRequest is malformed.
            DELETE
                Summary: delete a restaurant by ID.
                Headers: authorization.
                Responses:
                    204: the restaurant is deleted.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a restaurant with that ID does not exist.
    /menus
        POST
            Summary: create a menu.
            Headers: authorization.
            Body: PostMenuRequest.
            Responses:
                201: the menu is created and returned.
                401: the authorization token is missing or expired.
                403: the user is not a restaurateur or they are one but they do not own the restaurant.
                404: the restaurant referenced in the request does not exist.
                422: the PostMenuRequest is malformed.
        GET
            Summary: get a list of all menus belonging to a restaurant.
            Parameters: restaurant_id (str).
            Responses:
                200: a (potentially empty) list of the restaurant's menus is returned.
                404: a restaurant with that ID does not exist.
                422: restaurant_id is missing or malformed.
        /{id}
            GET
                Summary: get a menu by ID.
                Responses:
                    200: the menu is returned.
                    404: a menu with that ID does not exist.
            PATCH
                Summary: update a menu by ID.
                Headers: authorization.
                Body: PatchMenuRequest.
                Responses:
                    200: the menu is updated and returned.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a menu with that ID does not exist.
                    422: the PatchMenuRequest is malformed.
            DELETE
                Summary: delete a menu by ID.
                Headers: authorization.
                Responses:
                    204: the menu is deleted.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a menu with that ID does not exist.
    /menu-items
        POST
            Summary: create a menu item.
            Headers: authorization.
            Body: PostMenuItemRequest.
            Responses:
                201: the menu item is created and returned.
                401: the authorization token is missing or expired.
                403: the user is not a restaurateur or they are one but they do not own the restaurant.
                404: the menu referenced in the request does not exist.
                422: the PostMenuItemRequest is malformed.
        GET
            Summary: get a list of menu items for a given menu that have the query within their name. If no query is passed, return all menu items for that menu.
            Parameters: menu_id (str), query (optional str).
            Responses:
                200: a (potentially empty) list of matching menu items is returned.
                404: a menu with the given ID does not exist.
                422: menu_id is missing or either menu_id or query are malformed.
        /{id}
            GET
                Summary: get a menu item by ID.
                Responses:
                    200: the menu item is returned.
                    404: a menu item with that ID does not exist.
            PATCH
                Summary: update a menu item by ID.
                Headers: authorization.
                Body: PatchMenuItemRequest.
                Responses:
                    200: the menu item is updated and returned.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a menu item with that ID does not exist.
                    422: the PatchMenuItemRequest is malformed.
            DELETE
                Summary: delete a menu item by ID.
                Headers: authorization.
                Responses:
                    204: the menu item is deleted.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur or they are one but they do not own the restaurant.
                    404: a menu item with that ID does not exist.
    /users
        POST
            Summary: create a user.
            Body: PostUserRequest.
            Responses:
                201: the user is created and returned.
                409: a user with the same unique fields (e.g. email) already exists.
                422: the PostUserRequest is malformed.
        /{id}
            GET
                Summary: get a user by ID.
                Headers: authorization.
                Responses:
                    200: the user is returned.
                    401: the authorization token is missing or expired.
                    403: the user is not an admin or they are not managing themself.
                    404: a user with that ID does not exist.
            PATCH
                Summary: update a user by ID.
                Headers: authorization.
                Body: PatchUserRequest.
                Responses:
                    200: the user is updated and returned.
                    401: the authorization token is missing or expired.
                    403: the user is not an admin or they are not managing themself.
                    404: a user with that ID does not exist.
                    409: the update conflicts with an existing user (e.g. duplicate email).
                    422: the PatchUserRequest is malformed.
            DELETE
                Summary: delete a user by ID.
                Headers: authorization.
                Responses:
                    204: the user is deleted.
                    401: the authorization token is missing or expired.
                    403: the user is not an admin or they are not managing themself.
                    404: a user with that ID does not exist.
    /checkout
        POST
            Summary: create an order of the active cart
            Headers: authorization.
            Responses:
                201: the order is created and returned.
                400: the order would violate business constraints, such as ordering a deactivated item
                401: the authorization token is missing or expired.
                404: there is no active cart
    /orders
        GET
            Summary: get a list of all the customer's orders
            Headers: authorization.
            Responses:
                200: a (potentially empty) list of all matching orders is returned.
                401: the authorization token is missing or expired.
                403: the user is a restaurateur
                422: the request is malformed
        /restaurants/
            GET
                Summary: get a list of all orders placed to restaurants owned by the user
                Headers: authorization
                Query Parameters: status (for filtering)
                Responses:
                    200: a (potentially empty) list of all matching orders is returned.
                    401: the authorization token is missing or expired.
                    403: the user is not a restaurateur
                    422: the request is malformed
            /{restaurant_id}
                GET
                    Summary: Get a reverse chronological list of orders placed to the given restaurant
                    Headers: authorization
                    Query Parameters: status (for filtering)
                    Responses:
                        200: a (potentially empty) list of all matching orders is returned.
                        401: the authorization token is missing or expired.
                        403: the user is not a restaurateur
                        422: the request is malformed
        /{id}
            GET
                Summary: get an order by ID.
                Headers: authorization.
                Responses:
                    200: the order is returned.
                    401: the authorization token is missing or expired.
                    403: the user either doesn't own the order, or doesn't own the restaurant at which it was placed
                    404: an order with that ID does not exist.
            /cancel
                POST
                    Summary: cancel an order by ID.
                    Headers: authorization.
                    Responses:
                        200: the order is cancelled and the updated order is returned.
                        401: the authorization token is missing or expired.
                        403: the user either doesn't own the order, or doesn't own the restaurant at which it was placed
                        404: an order with that ID does not exist.
                        409: the order can no longer be cancelled.
            /status
                PATCH
                    Summary: update order status
                    Headers: authorization
                    Responses:
                        200: the order status was updated.
                        401: the authorization token is missing or expired.
                        403: the user either isn't a restaurateur, or they don't own the restaurant.
                        404: an order with that ID does not exist.
    /auth
        /login
            POST
                Summary: check credentials and create a session.
                Body: LoginRequest.
                Responses:
                    200: the credentials are valid and a session is created. A token is returned too.
                    401: the credentials are incorrect.
                    422: the LoginRequest is malformed.
        /logout
            POST
                Summary: delete the current session.
                Headers: authorization.
                Responses:
                    200: the session is deleted.
                    401: the authorization token is missing or expired.
    /carts
        GET
            Summary: get the current user's active cart.
            Headers: authorization.
            Responses:
                200: the active cart is returned.
                401: the authorization token is missing or expired.
                403: user is not a customer
                404: the user has no active cart.
        DELETE
            Summary: clear the current user's active cart.
            Headers: authorization.
            Responses:
                204: the active cart is cleared.
                401: the authorization token is missing or expired.
                403: user is not a customer
                404: the user has no active cart.
        /add
            POST
                Summary: add a menu item to the cart, or increase its quantity
                Headers: authorization.
                Body: PostCartItemRequest
                Responses:
                    201: a new cart item has been added.
                    400: constraint on cart item violated.
                    401: the authorization token is missing or expired.
                    403: user is not a customer
                    404: no active cart.
                    422: validation failed (e.g. negative quantity item).
        /activate
            POST
                Summary: make the cart for a restaurant the user's active cart.
                Headers: authorization.
                Parameters: restaurant_id
                Responses:
                    200: the cart is now active.
                    401: the authorization token is missing or expired.
                    403: user is not a customer
                    404: the restaurant does not exist.
        /{cart_item_id}
            PATCH
                Summary: update quantity of cart item
                Headers: authorization
                Body: PatchCartItemRequest
                Responses:
                    200: item updated.
                    401: the authorization token is missing or expired.
                    403: user is not a customer
                    404: cart item does not exist.
                    422: validation failed (e.g. negative quantity item).
            DELETE
                Summary: remove item from cart
                Headers: authorization
                Responses:
                    204: item removed
                    401: the authorization token is missing or expired.
                    403: user is not a customer
                    404: cart item does not exist.
            GET
                Summary: get a single cart item
                Headers: authorization
                Responses:
                    200: item returned
                    401: the authorization token is missing or expired.
                    403: user is not a customer
                    404: item not in the cart

NOT /api!

/web/restaurants/{restaurant-slug}/{menu-slug}/{id-slug}
    GET
        Summary: show the web page for a menu item.
        Responses:
            200: the HTML page is returned.
            404: no restaurant, menu, or item matches the given slugs. 
```

## Entity Relationship Diagram

![Entity Relationship Diagram](media/entity-relationship-diagram.png)
