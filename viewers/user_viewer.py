# meu_projeto/viewers/user_viewer.py
import tkinter as tk
from tkinter import ttk, messagebox
from ..models.user import User
from ..managers.user_manager import UserManager


class UserView(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("User Manager")
        self.geometry("720x420")
        self.resizable(False, False)

        self.manager = UserManager(db_path="users.db")

        self.tree = ttk.Treeview(self, columns=("id", "name", "email", "role"), show="headings", height=12)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Nome")
        self.tree.heading("email", text="Email")
        self.tree.heading("role", text="Papel")
        self.tree.column("id", width=60)
        self.tree.column("name", width=180)
        self.tree.column("email", width=240)
        self.tree.column("role", width=120)
        self.tree.pack(padx=12, pady=12, fill="x")

        form = ttk.Frame(self)
        form.pack(padx=12, fill="x")
        ttk.Label(form, text="ID").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text="Nome").grid(row=0, column=1, sticky="w")
        ttk.Label(form, text="Email").grid(row=0, column=2, sticky="w")
        ttk.Label(form, text="Papel").grid(row=0, column=3, sticky="w")

        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.role_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.id_var, width=8).grid(row=1, column=0, padx=4, pady=4)
        ttk.Entry(form, textvariable=self.name_var, width=20).grid(row=1, column=1, padx=4, pady=4)
        ttk.Entry(form, textvariable=self.email_var, width=30).grid(row=1, column=2, padx=4, pady=4)
        ttk.Entry(form, textvariable=self.role_var, width=15).grid(row=1, column=3, padx=4, pady=4)

        btns = ttk.Frame(self)
        btns.pack(padx=12, pady=8, fill="x")
        ttk.Button(btns, text="Adicionar", command=self._on_add).pack(side="left", padx=4)
        ttk.Button(btns, text="Atualizar selecionado", command=self._on_update).pack(side="left", padx=4)
        ttk.Button(btns, text="Desfazer última atualização", command=self._on_undo).pack(side="left", padx=4)
        ttk.Button(btns, text="Recarregar", command=self._refresh).pack(side="left", padx=4)

        self._refresh()

    def _refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for u in self.manager.list_users():
            self.tree.insert("", "end", values=(u.id, u.name, u.email, u.role))

    def _on_add(self):
        try:
            user = User(
                id=int(self.id_var.get()),
                name=self.name_var.get().strip(),
                email=self.email_var.get().strip(),
                role=self.role_var.get().strip(),
            )
            self.manager.create_user(id=user.id, name=user.name, email=user.email, role=user.role)
            self._refresh()
            self._clear_form()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _on_update(self):
        try:
            sel = self.tree.selection()
            if not sel:
                raise ValueError("Selecione um usuário na lista")
            values = self.tree.item(sel[0], "values")
            user_id = int(values[0])

            changes = {}
            if self.name_var.get().strip():
                changes["name"] = self.name_var.get().strip()
            if self.email_var.get().strip():
                changes["email"] = self.email_var.get().strip()
            if self.role_var.get().strip():
                changes["role"] = self.role_var.get().strip()

            if not changes:
                raise ValueError("Informe pelo menos um campo para atualizar (nome/email/papel)")

            self.manager.update_user(user_id, **changes)
            self._refresh()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _on_undo(self):
        try:
            undone = self.manager.undo_last_update()
            if undone:
                self._refresh()
                messagebox.showinfo("Desfeito", "Última atualização desfeita com sucesso.")
            else:
                messagebox.showwarning("Nada a desfazer", "Não há atualizações pendentes para desfazer.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _clear_form(self):
        self.id_var.set("")
        self.name_var.set("")
        self.email_var.set("")
        self.role_var.set("")


if __name__ == "__main__":
    app = UserView()
    app.mainloop()
