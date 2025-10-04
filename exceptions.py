class ValidationError(Exception):
    """Erro genérico de validação de campos."""
    pass

class InvalidLoginError(ValidationError):
    """Login inválido segundo regras de negócio."""
    pass

class InvalidPasswordError(ValidationError):
    """Senha inválida segundo política AWS IAM."""
    pass

class RepositoryError(Exception):
    """Erro genérico de repositório (I/O, DB etc)."""
    pass
