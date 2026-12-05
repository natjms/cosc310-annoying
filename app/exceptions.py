class AppBaseException(Exception):
    status_code = 500
    def __init__(self, message):
        super().__init__(message)
        # NOTE: if the message property is not explicitly declared here, the
        # Python interpreter may complain that the exception does not have
        # such a property
        self.message = message


class MissingValueException(AppBaseException):
    """
    A generic exception to be raised by when the user expected something but
    nothing was found. For example, if the user requested a restaurant by ID and
    the ID is valid, but no such restaurant exists.
    """
    status_code = 404


class ResourceConflictException(AppBaseException):
    """
    An exception that indicates something conflicts with something else. For example,
    only one user can have a given username. If you attempt to create a second user
    with the same username, that may be well described by this exception
    """
    status_code = 409


class ConstraintViolationException(AppBaseException):
    """
    An exception indicating that a rule defined by business logic has been
    violated. Typically handled on the route layer as a 400 error
    """
    status_code = 400


class AuthenticationException(AppBaseException):
    """
    Thrown when an actor has not been authenticated, and the attempted action
    requires authentication
    """
    status_code = 401


class AuthorizationException(AppBaseException):
    """
    Thrown when an actor has been authenticated, and the attempted action is not
    something for which they have been authorized
    """
    status_code = 400
