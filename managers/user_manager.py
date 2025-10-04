# meu_projeto/managers/user_manager.py
from __future__ import annotations
from typing import List
from ..models.user import User
from ..repository import InMemoryUserRepository, FileUserRepository, LoggingUserRepository
from ..service import UserService


class UserManager:
    def __init__(self, db_path: str = "users.db") -> None:
        base_ram = InMemoryUserRepository()
        base_file = FileUserRepository(db_path)

        # Ative/desative logging aqui (Decorator)
        self.ram_repo = LoggingUserRepository(base_ram)
        self.file_repo = LoggingUserRepository(base_file)

        self.service = UserService(self.ram_repo, self.file_repo)
        # carrega arquivo no RAM (espelha) com logging
        for u in self.file_repo.list_all():
            self.ram_repo.update(u)

    def create_user(self, *, id: int, name: str, email: str, role: str) -> User:
        return self.service.register_user(id=id, name=name, email=email, role=role)

    def list_users(self) -> List[User]:
        return self.ram_repo.list_all()

    def update_user(self, user_id: int, **changes) -> User:
        return self.service.update_user(user_id, **changes)

    def undo_last_update(self) -> bool:
        return self.service.undo_last_update()

    def add_user(self, user: User) -> None:
        if not user.email:
            raise ValueError("email obrigatório")
        self.ram_repo.add(user)
        self.file_repo.add(user)
