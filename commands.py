# meu_projeto/commands.py
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Protocol, Optional, Dict, Any, List
from .models.user import User


class UserRepositoryPort(Protocol):
    def get_by_id(self, user_id: int) -> Optional[User]: ...
    def update(self, user: User) -> None: ...


class Command(Protocol):
    def execute(self) -> Any: ...
    def undo(self) -> None: ...


class UpdateUndoStack:
    """
    Guarda SOMENTE comandos de atualização que suportam undo
    (requisito: desfazer apenas a ÚLTIMA atualização).
    """
    def __init__(self) -> None:
        self._stack: List[Command] = []

    def push(self, cmd: Command) -> None:
        self._stack.append(cmd)

    def has_items(self) -> bool:
        return bool(self._stack)

    def pop_and_undo(self) -> bool:
        if self._stack:
            self._stack.pop().undo()
            return True
        return False


@dataclass
class UpdateUserCommand:
    repo: UserRepositoryPort
    user_id: int
    changes: Dict[str, Any]
    _memento: Dict[str, Any] = field(default_factory=dict, init=False)

    def execute(self) -> User:
        u = self.repo.get_by_id(self.user_id)
        if not u:
            raise KeyError(f"Usuário {self.user_id} não encontrado")

        # salva estado anterior (Memento)
        self._memento = u.create_memento()

        # aplica mudanças mínimas
        if "name" in self.changes and self.changes["name"] != u.name:
            u.name = self.changes["name"]
        if "email" in self.changes and self.changes["email"] != u.email:
            u.email = self.changes["email"]
        if "role" in self.changes and self.changes["role"] != u.role:
            u.role = self.changes["role"]

        self.repo.update(u)
        return u

    def undo(self) -> None:
        u = self.repo.get_by_id(self.user_id)
        if not u or not self._memento:
            return
        u.restore_memento(self._memento)
        self.repo.update(u)
