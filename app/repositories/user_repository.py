from app.models.user import User
from app.schemas.user import UserCreateDB, UserUpdate
from app.repositories.CRUDBase import CRUDBase


class UserRepository(CRUDBase[User, UserCreateDB, UserUpdate]):
    def __init__(self):
        super().__init__(User)
