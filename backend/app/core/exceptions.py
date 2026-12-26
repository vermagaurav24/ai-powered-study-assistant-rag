class AppException(Exception):

    def __init__(
        self,
        message: str,
        status_code: int = 400,
    ):
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class UserAlreadyExistsException(AppException):

    def __init__(
        self,
        message: str = "Email already registered.",
    ):
        super().__init__(
            message=message,
            status_code=409,
        )


class InvalidCredentialsException(AppException):

    def __init__(
        self,
        message: str = "Invalid email or password.",
    ):
        super().__init__(
            message=message,
            status_code=401,
        )


class DocumentExtractionException(AppException):

    def __init__(
        self,
        message: str = "Failed to extract document text.",
    ):
        super().__init__(
            message=message,
            status_code=422,
        )