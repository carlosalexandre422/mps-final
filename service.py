# meu_projeto/service.py
from typing import Dict, Any, List
from .models.user import User
from .validation import UserValidator, build_create_user_pipeline, build_update_user_pipeline
from .repository import InMemoryUserRepository, FileUserRepository
from .exceptions import RepositoryError
from .commands import UpdateUserCommand, UpdateUndoStack


class UserService:
    def __init__(self,
                 ram_repo: InMemoryUserRepository,
                 file_repo: FileUserRepository):
        self.validator = UserValidator()
        self.ram = ram_repo
        self.file = file_repo
        self._update_undo = UpdateUndoStack()

    # ---- Cadastro usando Chain of Responsibility ----
    def register_user(self, *, id: int, name: str, email: str, role: str) -> User:
        data = {"id": id, "name": name, "email": email, "role": role}
        # pipeline de validação de cadastro (inclui unicidade de id)
        create_chain = build_create_user_pipeline()
        create_chain.handle(data, repo=self.ram)

        # criação e persistência
        user = User(**data)
        try:
            self.ram.add(user)
            self.file.add(user)
        except Exception as e:
            raise RepositoryError(f"Erro ao salvar usuário: {e}")
        return user

    # ---- Atualização via Command + Chain (só campos alterados) ----
    def update_user(self, user_id: int, **changes) -> User:
        # apenas valida o que veio no changes
        update_chain = build_update_user_pipeline(changes)
        update_chain.handle(changes, repo=self.ram)

        cmd = UpdateUserCommand(repo=self.ram, user_id=user_id, changes=changes)
        user = cmd.execute()
        self.file.update(user)
        self._update_undo.push(cmd)
        return user

    def undo_last_update(self) -> bool:
        undone = self._update_undo.pop_and_undo()
        if undone:
            for u in self.ram.list_all():
                self.file.update(u)
        return undone
