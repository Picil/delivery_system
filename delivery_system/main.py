"""Tkinter GUI для системы учёта доставки заказов."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from database import init_db, seed_demo_data
import services as s

STATUS = list(s.ALLOWED_STATUSES)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Доставка заказов")
        self.geometry("1020x640")
        self.minsize(900, 560)
        init_db(); seed_demo_data()

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f6fb")
        style.configure("TLabel", background="#f4f6fb", font=("Segoe UI", 10))
        style.configure("TLabelframe", background="#f4f6fb")
        style.configure("TLabelframe.Label", background="#f4f6fb", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", padding=6)
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=10, pady=10)
        self.tab_c = ttk.Frame(nb); self.tab_k = ttk.Frame(nb); self.tab_o = ttk.Frame(nb)
        nb.add(self.tab_c, text="Клиенты"); nb.add(self.tab_k, text="Курьеры"); nb.add(self.tab_o, text="Заказы")
        self.build_clients(); self.build_couriers(); self.build_orders()
        self.refresh_all()

    def refresh_all(self):
        self.clients(); self.couriers(); self.orders()

    def ask(self, title: str, ok):
        if messagebox.askyesno("Подтверждение", title):
            try:
                ok(); self.refresh_all(); messagebox.showinfo("Успех", "Готово.")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def table(self, parent, cols, widths, row=3):
        f = ttk.LabelFrame(parent, text="Список", padding=8); f.pack(fill="both", expand=True, padx=10, pady=6)
        tv = ttk.Treeview(f, columns=cols, show="headings", height=row)
        for c, w in zip(cols, widths):
            tv.heading(c, text=c.upper()); tv.column(c, width=w, anchor="w")
        tv.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(f, orient="vertical", command=tv.yview); tv.configure(yscrollcommand=sb.set); sb.pack(side="right", fill="y")
        return tv

    def build_clients(self):
        f = ttk.LabelFrame(self.tab_c, text="Новый клиент", padding=10); f.pack(fill="x", padx=10, pady=10)
        self.cn, self.cp, self.ca = ttk.Entry(f, width=26), ttk.Entry(f, width=18), ttk.Entry(f, width=60)
        for i, (t, e) in enumerate([("Имя", self.cn), ("Телефон", self.cp), ("Адрес", self.ca)]):
            ttk.Label(f, text=t).grid(row=i, column=0, sticky="w"); e.grid(row=i, column=1, padx=6, pady=3, sticky="we")
        f.columnconfigure(1, weight=1)
        ttk.Button(f, text="Добавить", command=self.add_client).grid(row=0, column=2, padx=6)
        ttk.Button(f, text="Удалить", command=self.del_client).grid(row=1, column=2, padx=6)
        ttk.Button(f, text="Обновить", command=self.clients).grid(row=2, column=2, padx=6)
        self.cv = self.table(self.tab_c, ("id", "name", "phone", "address"), (60, 200, 150, 430))

    def build_couriers(self):
        f = ttk.LabelFrame(self.tab_k, text="Новый курьер", padding=10); f.pack(fill="x", padx=10, pady=10)
        self.kn, self.kp = ttk.Entry(f, width=26), ttk.Entry(f, width=18)
        for i, (t, e) in enumerate([("Имя", self.kn), ("Телефон", self.kp)]):
            ttk.Label(f, text=t).grid(row=i, column=0, sticky="w"); e.grid(row=i, column=1, padx=6, pady=3, sticky="we")
        f.columnconfigure(1, weight=1)
        ttk.Button(f, text="Добавить", command=self.add_courier).grid(row=0, column=2, padx=6)
        ttk.Button(f, text="Удалить", command=self.del_courier).grid(row=1, column=2, padx=6)
        ttk.Button(f, text="Обновить", command=self.couriers).grid(row=2, column=2, padx=6)
        self.kv = self.table(self.tab_k, ("id", "name", "phone"), (70, 260, 200))

    def build_orders(self):
        f = ttk.LabelFrame(self.tab_o, text="Новый заказ", padding=10); f.pack(fill="x", padx=10, pady=10)
        self.oc, self.od, self.oa = ttk.Combobox(f, state="readonly", width=42), ttk.Entry(f, width=50), ttk.Entry(f, width=50)
        self.ok, self.os = ttk.Combobox(f, state="readonly", width=34), ttk.Combobox(f, state="readonly", width=16, values=STATUS)
        for i, (t, e) in enumerate([("Клиент", self.oc), ("Описание", self.od), ("Адрес", self.oa)]):
            ttk.Label(f, text=t).grid(row=i, column=0, sticky="w"); e.grid(row=i, column=1, padx=6, pady=3, sticky="we")
        ttk.Button(f, text="Создать", command=self.add_order).grid(row=0, column=2, padx=6)
        ttk.Button(f, text="Курьер", command=self.set_courier).grid(row=1, column=2, padx=6)
        ttk.Button(f, text="Статус", command=self.set_status).grid(row=2, column=2, padx=6)
        ttk.Label(f, text="Назначение:").grid(row=3, column=0, sticky="w"); self.ok.grid(row=3, column=1, padx=6, pady=3, sticky="w")
        ttk.Label(f, text="Статус:").grid(row=4, column=0, sticky="w"); self.os.grid(row=4, column=1, padx=6, pady=3, sticky="w")
        f.columnconfigure(1, weight=1)
        bar = ttk.Frame(self.tab_o); bar.pack(fill="x", padx=10, pady=4)
        ttk.Button(bar, text="Удалить заказ", command=self.del_order).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Обновить", command=self.orders).pack(side="left")
        self.ov = self.table(self.tab_o, ("id", "client", "courier", "status", "description", "address", "created_at"), (55, 150, 150, 100, 200, 190, 140), row=10)
        self.ov.bind("<Double-1>", self.edit_order_popup)

    def selected(self, tv):
        sel = tv.selection()
        return int(tv.item(sel[0], "values")[0]) if sel else None

    def clients(self):
        self.cv.delete(*self.cv.get_children())
        items = s.list_clients()
        for c in items: self.cv.insert("", "end", values=(c.id, c.name, c.phone, c.address))
        self.cl = {f"{c.id} — {c.name}": c.id for c in items}; self.oc["values"] = list(self.cl)

    def couriers(self):
        self.kv.delete(*self.kv.get_children())
        items = s.list_couriers()
        for c in items: self.kv.insert("", "end", values=(c.id, c.name, c.phone))
        self.kl = {f"{c.id} — {c.name}": c.id for c in items}; self.ok["values"] = list(self.kl)

    def orders(self):
        self.ov.delete(*self.ov.get_children())
        for o in s.list_orders():
            self.ov.insert("", "end", values=(o.id, o.client_name, o.courier_name or "—", o.status, o.description, o.delivery_address, o.created_at))
        self.clients(); self.couriers()

    def add_client(self):
        if not all((self.cn.get().strip(), self.cp.get().strip(), self.ca.get().strip())):
            return messagebox.showwarning("Проверка", "Заполните имя, телефон и адрес.")
        self.ask("Добавить клиента?", lambda: (s.add_client(self.cn.get().strip(), self.cp.get().strip(), self.ca.get().strip()), [e.delete(0, "end") for e in (self.cn, self.cp, self.ca)]))

    def add_courier(self):
        if not all((self.kn.get().strip(), self.kp.get().strip())):
            return messagebox.showwarning("Проверка", "Заполните имя и телефон.")
        self.ask("Добавить курьера?", lambda: (s.add_courier(self.kn.get().strip(), self.kp.get().strip()), self.kn.delete(0, "end"), self.kp.delete(0, "end")))

    def add_order(self):
        c, d, a = self.oc.get().strip(), self.od.get().strip(), self.oa.get().strip()
        if c not in getattr(self, "cl", {}):
            return messagebox.showwarning("Проверка", "Выберите клиента из списка заново.")
        if not d or not a:
            return messagebox.showwarning("Проверка", "Заполните описание и адрес.")
        self.ask("Создать заказ?", lambda: (s.add_order(self.cl[c], d, a), self.od.delete(0, "end"), self.oa.delete(0, "end")))

    def set_courier(self):
        oid, k = self.selected(self.ov), self.ok.get().strip()
        if not oid or not k: return messagebox.showwarning("Проверка", "Выберите заказ и курьера.")
        self.ask("Назначить курьера?", lambda: s.assign_courier(oid, self.kl[k]))

    def set_status(self):
        oid, st = self.selected(self.ov), self.os.get().strip()
        if not oid or not st: return messagebox.showwarning("Проверка", "Выберите заказ и статус.")
        self.ask("Изменить статус?", lambda: s.set_order_status(oid, st))

    def edit_order_popup(self, event=None):
        sel = self.ov.selection()
        if not sel:
            return messagebox.showwarning("Проверка", "Выберите заказ в таблице.")
        vals = self.ov.item(sel[0], "values")
        oid, old_k, old_st = int(vals[0]), vals[2], vals[3]

        win = tk.Toplevel(self)
        win.title(f"Редактирование заказа #{oid}")
        win.geometry("430x180")
        win.resizable(False, False)

        ttk.Label(win, text=f"Заказ #{oid}", font=("Segoe UI", 11, "bold")).pack(pady=(10, 4))
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)

        ks = ["—"] + list(getattr(self, "kl", {}))
        ck, cs = ttk.Combobox(f, state="readonly", values=ks, width=40), ttk.Combobox(f, state="readonly", values=STATUS, width=18)
        ck.set(old_k if old_k in getattr(self, "kl", {}) else "—")
        cs.set(old_st if old_st in STATUS else STATUS[0])

        ttk.Label(f, text="Курьер:").grid(row=0, column=0, sticky="w", pady=4)
        ck.grid(row=0, column=1, padx=6, sticky="we")
        ttk.Label(f, text="Статус:").grid(row=1, column=0, sticky="w", pady=4)
        cs.grid(row=1, column=1, padx=6, sticky="we")
        f.columnconfigure(1, weight=1)

        def save():
            new_k, new_st = ck.get().strip(), cs.get().strip()
            try:
                if new_st != old_st:
                    s.set_order_status(oid, new_st)
                if new_k != old_k:
                    s.unassign_courier(oid) if new_k == "—" else s.assign_courier(oid, self.kl[new_k])
                win.destroy()
                self.refresh_all()
                messagebox.showinfo("Успех", "Заказ обновлён.")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        ttk.Button(f, text="Сохранить", command=save).grid(row=2, column=1, sticky="e", pady=10)
        ttk.Button(f, text="Отмена", command=win.destroy).grid(row=2, column=0, sticky="w", pady=10)

    def del_client(self):
        oid = self.selected(self.cv)
        if not oid: return messagebox.showwarning("Проверка", "Выберите клиента.")
        self.ask("Удалить клиента?", lambda: s.delete_client(oid))

    def del_courier(self):
        oid = self.selected(self.kv)
        if not oid: return messagebox.showwarning("Проверка", "Выберите курьера.")
        self.ask("Удалить курьера?", lambda: s.delete_courier(oid))

    def del_order(self):
        oid = self.selected(self.ov)
        if not oid: return messagebox.showwarning("Проверка", "Выберите заказ.")
        self.ask("Удалить заказ?", lambda: s.delete_order(oid))


if __name__ == "__main__":
    App().mainloop()
