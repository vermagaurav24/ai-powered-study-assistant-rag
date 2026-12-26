from app.core.exceptions import UserAlreadyExistsException
from app.features.auth.security import hash_password
from app.features.users.model import User
from app.features.users.repository import UserRepository
from app.features.users.schemas import UserCreate
from app.features.auth.security import (
    create_access_token,
    verify_password,
)
from app.core.exceptions import (
    InvalidCredentialsException,
    UserAlreadyExistsException,
)

class UserService:

    def __init__(
        self,
        repository: UserRepository,
    ):
        self.repository = repository

    async def email_exists(
        self,
        email: str,
    ) -> bool:

        user = await self.repository.get_by_email(
            email
        )

        return user is not None

    async def register(
        self,
        data: UserCreate,
    ) -> User:

        existing_user = (
            await self.repository.get_by_email(
                data.email
            )
        )

        if existing_user:
            raise UserAlreadyExistsException(
                "Email already registered."
            )

        hashed_password = hash_password(
            data.password
        )

        user = User(
            full_name=data.full_name,
            email=data.email,
            hashed_password=hashed_password,
        )

        return await self.repository.create(user)

    async def login(
        self,
        email: str,
        password: str,
    ) -> str:

        user = await self.repository.get_by_email(
            email
        )

        if not user:
            raise InvalidCredentialsException(
                "Invalid email or password."
            )

        password_valid = verify_password(
            password,
            user.hashed_password,
        )

        if not password_valid:
            raise ValueError(
                "Invalid email or password."
            )

        return create_access_token(
            str(user.id)
        )

