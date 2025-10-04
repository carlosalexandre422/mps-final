# meu_projeto/repository.py
import os
import pickle
from typing import Optional, List, Protocol, Callable
from .models.user import User
from .exceptions import RepositoryError


class UserRepositoryLike(Protocol):
    def add(self, user: User) -> None: ...
    def find(self, login: str) -> Optional[User]: ...
    def list_all(self) -> List[User]: ...
    def get_by_id(self, user_id: int) -> Optional[User]: ...
    def update(self, user: User) -> None: ...


class InMemoryUserRepository:
    """
    Repositório em memória.
    Mantém compatibilidade com o legado (find(login)), mas adiciona list_all/get_by_id/update.
    """
    def __init__(self):
        self._storage: List[User] = []

    # --- legado (se ainda existir fluxo com login/password) ---
    def add(self, user: User) -> None:
        self._storage.append(user)

    def find(self, login: str) -> Optional[User]:
        # Mantido por compatibilidade; se User não tiver 'login', ignora.
        return next((u for u in self._storage if getattr(u, "login", None) == login), None)

    # --- métodos usados por Command/Memento e UI ---
    def list_all(self) -> List[User]:
        return list(self._storage)

    def get_by_id(self, user_id: int) -> Optional[User]:
        return next((u for u in self._storage if getattr(u, "id", None) == user_id), None)

    def update(self, user: User) -> None:
        for i, u in enumerate(self._storage):
            if getattr(u, "id", None) == getattr(user, "id", None):
                self._storage[i] = user
                return
        # fallback: insere se não achou
        self._storage.append(user)


class FileUserRepository:
    """
    Repositório baseado em arquivo (pickle).
    Mantém compatibilidade com o legado e adiciona métodos para Command/Memento.
    """
    def __init__(self, path: str):
        self.path = path

    def _load_all(self) -> List[User]:
        if not os.path.exists(self.path):
            return []
        try:
            with open(self.path, "rb") as f:
                return pickle.load(f)
        except Exception as e:
            raise RepositoryError(f"Falha ao ler arquivo: {e}")

    def _save_all(self, users: List[User]) -> None:
        try:
            with open(self.path, "wb") as f:
                pickle.dump(users, f)
        except Exception as e:
            raise RepositoryError(f"Falha ao gravar arquivo: {e}")

    # --- legado ---
    def add(self, user: User) -> None:
        users = self._load_all()
        users.append(user)
        self._save_all(users)

    def find(self, login: str) -> Optional[User]:
        users = self._load_all()
        return next((u for u in users if getattr(u, "login", None) == login), None)

    # --- métodos usados por Command/Memento e UI ---
    def list_all(self) -> List[User]:
        return self._load_all()

    def get_by_id(self, user_id: int) -> Optional[User]:
        users = self._load_all()
        return next((u for u in users if getattr(u, "id", None) == user_id), None)

    def update(self, user: User) -> None:
        users = self._load_all()
        updated = False
        for i, u in enumerate(users):
            if getattr(u, "id", None) == getattr(user, "id", None):
                users[i] = user
                updated = True
                break
        if not updated:
            users.append(user)
        self._save_all(users)


# --------- DECORATOR: Logging sobre qualquer repo ---------
class LoggingUserRepository:
    """
    Decorator que adiciona logging a um repositório sem alterar sua implementação.
    """
    def __init__(self, repo: UserRepositoryLike, logger: Callable[[str], None] = print):
        self._repo = repo
        self._log = logger

    # delega métodos, logando antes/depois conforme necessário
    def add(self, user: User) -> None:
        self._log(f"[Repo] add: {getattr(user, 'id', '?')}")
        return self._repo.add(user)

    def find(self, login: str) -> Optional[User]:
        self._log(f"[Repo] find(login={login})")
        return self._repo.find(login)

    def list_all(self) -> List[User]:
        self._log("[Repo] list_all")
        return self._repo.list_all()

    def get_by_id(self, user_id: int) -> Optional[User]:
        self._log(f"[Repo] get_by_id({user_id})")
        return self._repo.get_by_id(user_id)

    def update(self, user: User) -> None:
        self._log(f"[Repo] update: {getattr(user, 'id', '?')}")
        return self._repo.update(user)
