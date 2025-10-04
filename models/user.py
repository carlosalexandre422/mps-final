# meu_projeto/models/user.py
from dataclasses import dataclass


@dataclass
class User:
    """Representa um usuário do sistema."""
    id: int
    name: str
    email: str
    role: str

    def is_admin(self) -> bool:
        """Verifica se o usuário possui perfil de administrador."""
        return self.role == "admin"

    # ---- Memento API (snapshot/restore do estado) ----
    def create_memento(self) -> dict:
        """Captura um snapshot mínimo para desfazer uma atualização."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
        }

    def restore_memento(self, snap: dict) -> None:
        """Restaura o último snapshot salvo (memento)."""
        self.id = snap["id"]
        self.name = snap["name"]
        self.email = snap["email"]
        self.role = snap["role"]
