# meu_projeto/validation.py
import re
from typing import Optional, Dict, Any, Protocol


# --------- Validações atômicas (úteis isoladas) ---------
class UserValidator:
    """Validações simples para User(id, name, email, role)."""

    def validate_id(self, user_id: int) -> None:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("id deve ser um inteiro positivo")

    def validate_name(self, name: str) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name é obrigatório")

    def validate_email(self, email: str) -> None:
        # validação simples/rápida
        if not isinstance(email, str) or "@" not in email or "." not in email:
            raise ValueError("email inválido")

    def validate_role(self, role: str) -> None:
        if not isinstance(role, str) or not role.strip():
            raise ValueError("role é obrigatório")


# --------- Chain of Responsibility ---------
class RepoPort(Protocol):
    def get_by_id(self, user_id: int) -> Optional[Any]: ...
    def list_all(self) -> list: ...


class Handler:
    """Base de um nó da corrente de validação."""
    def __init__(self, nxt: Optional["Handler"] = None):
        self._nxt = nxt

    def handle(self, data: Dict[str, Any], *, repo: Optional[RepoPort] = None) -> None:
        self._process(data, repo=repo)
        if self._nxt:
            self._nxt.handle(data, repo=repo)

    def _process(self, data: Dict[str, Any], *, repo: Optional[RepoPort] = None) -> None:
        pass


class IdPositive(Handler):
    def _process(self, d, *, repo=None):
        if not isinstance(d.get("id"), int) or d["id"] <= 0:
            raise ValueError("id deve ser inteiro positivo")


class NameNotEmpty(Handler):
    def _process(self, d, *, repo=None):
        if not isinstance(d.get("name"), str) or not d["name"].strip():
            raise ValueError("name é obrigatório")


class EmailFormat(Handler):
    _re = re.compile(r".+@.+\..+")
    def _process(self, d, *, repo=None):
        email = d.get("email", "")
        if not isinstance(email, str) or not self._re.match(email):
            raise ValueError("email inválido")


class RoleNotEmpty(Handler):
    def _process(self, d, *, repo=None):
        role = d.get("role", "")
        if not isinstance(role, str) or not role.strip():
            raise ValueError("role é obrigatório")


class UniqueIdOnCreate(Handler):
    """Garante unicidade do ID somente no CADASTRO."""
    def _process(self, d, *, repo: Optional[RepoPort] = None):
        if not repo:
            return
        uid = d.get("id")
        if repo.get_by_id(uid) is not None:
            raise ValueError(f"id '{uid}' já existe")


# --------- Montadores de pipeline ---------
def build_create_user_pipeline() -> Handler:
    """
    Pipeline para cadastro: ID > 0, nome, e-mail, role, e unicidade de id.
    """
    return IdPositive(NameNotEmpty(EmailFormat(RoleNotEmpty(UniqueIdOnCreate()))))


def build_update_user_pipeline(changes: Dict[str, Any]) -> Handler:
    """
    Pipeline para atualização: valida somente o que vai mudar.
    """
    head: Optional[Handler] = None
    cur: Optional[Handler] = None

    def append(h: Handler):
        nonlocal head, cur
        if head is None:
            head = cur = h
        else:
            cur._nxt = h
            cur = h

    if "name" in changes:
        append(NameNotEmpty())
    if "email" in changes:
        append(EmailFormat())
    if "role" in changes:
        append(RoleNotEmpty())

    # se nada pra validar, devolve um handler no-op
    return head or Handler()
