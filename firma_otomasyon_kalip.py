import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
import csv
import re

class BerrinOptikApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # [DEĞİŞTİR] Buraya firma adını yazın
        self.title("FİRMA ADI Otomasyon") 
        self.geometry("1550x900") # Increased size for new filters
        
        # Configure style
        self.style = ttk.Style(self)
        self.style.theme_use('clam') # Use a cleaner theme if available
        
        # Database setup
        # [DEĞİŞTİR] Veritabanı adını firma adına göre değiştirebilirsiniz
        self.db_name = "firma_otomasyon.db" 
        self.init_db()

        # Main Layout
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tabs
        # Tabs
        self.create_customer_tab()
        self.create_transaction_tab()
        self.create_report_tab()

        # Branding
        self.create_branding()

    def create_branding(self):
        # About Button (Top Right)
        # We can place it in the notebook's empty space or just pack it at the bottom.
        # Let's put a small footer frame.
        footer_frame = ttk.Frame(self)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        lbl_powered = ttk.Label(footer_frame, text="Powered by AYASCELL", font=("Arial", 8, "italic"), foreground="gray")
        lbl_powered.pack(side=tk.RIGHT)
        
        btn_about = ttk.Button(footer_frame, text="Hakkında", width=10, command=self.show_about)
        btn_about.pack(side=tk.LEFT)

    def show_about(self):
        about_win = tk.Toplevel(self)
        about_win.title("Hakkında")
        about_win.geometry("300x250")
        
        ttk.Label(about_win, text="Firma Otomasyonu v1.0", font=("Arial", 12, "bold")).pack(pady=20)
        ttk.Label(about_win, text="Yapımcı: AYASCELL", font=("Arial", 10)).pack(pady=5)
        ttk.Label(about_win, text="Powered by AYASCELL", font=("Arial", 10, "italic", "bold"), foreground="blue").pack(pady=20)
        
        ttk.Button(about_win, text="Kapat", command=about_win.destroy).pack(pady=10)

    def init_db(self):
        """Initialize the database tables."""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tc_no TEXT,
                full_name TEXT NOT NULL,
                phone TEXT,
                address TEXT,
                email TEXT,
                registration_date TEXT
            )
        ''')
        
        # Migration for existing DBs that might miss registration_date
        try:
            cursor.execute("ALTER TABLE customers ADD COLUMN registration_date TEXT")
        except sqlite3.OperationalError:
            pass # Column already exists
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                payment_status TEXT DEFAULT 'Ödendi',
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')
        
        # Migration for payment_status
        try:
            cursor.execute("ALTER TABLE transactions ADD COLUMN payment_status TEXT DEFAULT 'Ödendi'")
        except sqlite3.OperationalError:
            pass

        conn.commit()
        conn.close()

    def normalize_date(self, date_str):
        """
        Tries to convert various date formats to YYYY-MM-DD.
        Supported formats: YYYY-MM-DD, DD.MM.YYYY, DD/MM/YYYY, YYYY/MM/DD
        Raises ValueError if invalid.
        """
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d")
            
        date_str = date_str.strip()
        
        formats = [
            "%Y-%m-%d", # 2025-11-01
            "%Y-%m-%-d", # 2025-11-1 (Linux/Mac)
            "%Y-%m-%#d", # 2025-11-1 (Windows)
            "%d.%m.%Y", # 01.11.2025
            "%d.%m.%y", # 01.11.25
            "%-d.%-m.%Y", # 1.11.2025
            "%d/%m/%Y", # 01/11/2025
            "%d/%m/%y", # 01/11/25
            "%-d/%-m/%Y", # 1/11/2025
            "%Y/%m/%d"  # 2025/11/01
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        raise ValueError(f"Geçersiz tarih: {date_str}")

    # ==========================================
    # Tab 1: Customer Management (Müşteri Yönetimi)
    # ==========================================
    def create_customer_tab(self):
        self.tab_customers = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_customers, text="Müşteri Yönetimi")

        # Input Frame
        input_frame = ttk.LabelFrame(self.tab_customers, text="Müşteri Ekle / Güncelle", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Grid Layout for Inputs
        ttk.Label(input_frame, text="TC Kimlik No:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.cust_tc_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cust_tc_var).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Ad Soyad:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.cust_name_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cust_name_var).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Telefon:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.cust_phone_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cust_phone_var).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="E-posta:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.cust_email_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cust_email_var).grid(row=1, column=3, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Kayıt Tarihi:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.cust_reg_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(input_frame, textvariable=self.cust_reg_date_var).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Adres:").grid(row=2, column=2, padx=5, pady=5, sticky=tk.NW)
        self.cust_address_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cust_address_var, width=30).grid(row=2, column=3, padx=5, pady=5, sticky=tk.W)

        # Buttons
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Müşteri Ekle", command=self.add_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Seçileni Güncelle", command=self.update_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Alanları Temizle", command=self.clear_customer_fields).pack(side=tk.LEFT, padx=5)

        # Search & Filter Frame
        search_frame = ttk.LabelFrame(self.tab_customers, text="Arama ve Filtreleme", padding=10)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(search_frame, text="Ara (TC, Ad, Tel, vb.):").pack(side=tk.LEFT, padx=5)
        self.cust_search_var = tk.StringVar()
        self.cust_search_var.trace("w", lambda name, index, mode: self.load_customers())
        ttk.Entry(search_frame, textvariable=self.cust_search_var, width=20).pack(side=tk.LEFT, padx=5)

        ttk.Label(search_frame, text="Kayıt Başlangıç:").pack(side=tk.LEFT, padx=5)
        self.cust_filter_start_date = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.cust_filter_start_date, width=10).pack(side=tk.LEFT, padx=5)

        ttk.Label(search_frame, text="Bitiş:").pack(side=tk.LEFT, padx=5)
        self.cust_filter_end_date = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.cust_filter_end_date, width=10).pack(side=tk.LEFT, padx=5)

        ttk.Button(search_frame, text="Filtrele", command=self.load_customers).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Filtreleri Temizle", command=self.clear_customer_filters).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Listeyi Excel'e Aktar", command=self.export_customers_to_csv).pack(side=tk.RIGHT, padx=5)

        # Customer List
        list_frame = ttk.LabelFrame(self.tab_customers, text="Müşteri Listesi", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("id", "tc", "name", "phone", "email", "reg_date", "address")
        self.cust_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        # Configure headings with sorting
        headers = {
            "id": "ID", "tc": "TC Kimlik No", "name": "Ad Soyad",
            "phone": "Telefon", "email": "E-posta", "reg_date": "Kayıt Tarihi", "address": "Adres"
        }
        for col in columns:
            self.cust_tree.heading(col, text=headers[col], command=lambda c=col: self.sort_treeview(self.cust_tree, c, False))

        self.cust_tree.column("id", width=30)
        self.cust_tree.column("tc", width=100)
        self.cust_tree.column("name", width=150)
        self.cust_tree.column("phone", width=100)
        self.cust_tree.column("email", width=150)
        self.cust_tree.column("reg_date", width=100)
        self.cust_tree.column("address", width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.cust_tree.yview)
        self.cust_tree.configure(yscroll=scrollbar.set)
        
        self.cust_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.cust_tree.bind("<<TreeviewSelect>>", self.on_customer_select)
        
        self.load_customers()

    def sort_treeview(self, tree, col, reverse):
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        
        try:
            l.sort(key=lambda t: float(t[0]), reverse=reverse)
        except ValueError:
            l.sort(reverse=reverse)

        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)

        tree.heading(col, command=lambda: self.sort_treeview(tree, col, not reverse))

    def validate_phone(self, phone):
        """
        Validates phone number.
        Must contain at least 10 digits.
        """
        if not phone:
            return True # Allow empty if not mandatory? Let's say it's optional but if entered must be valid.
            # If mandatory, change to False. User didn't specify mandatory, but said "yanlış veri girişi olmamalı".
            # Let's assume optional but strict if present.
        
        digits = re.sub(r'\D', '', phone)
        if len(digits) < 10:
            return False
        return True

    def validate_email(self, email):
        """
        Validates email address using regex.
        """
        if not email:
            return True # Optional
        
        # Simple regex for email
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(pattern, email):
            return False
        return True

    def add_customer(self):
        name = self.cust_name_var.get()
        phone = self.cust_phone_var.get()
        email = self.cust_email_var.get()
        
        if not name:
            messagebox.showerror("Hata", "Ad Soyad gereklidir!")
            return
            
        if not self.validate_phone(phone):
            messagebox.showerror("Hata", "Geçersiz Telefon Numarası! En az 10 haneli olmalıdır.")
            return

        if not self.validate_email(email):
            messagebox.showerror("Hata", "Geçersiz E-posta Adresi!")
            return

        try:
            reg_date = self.normalize_date(self.cust_reg_date_var.get())
        except ValueError as e:
            messagebox.showerror("Hata", str(e))
            return

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO customers (tc_no, full_name, phone, address, email, registration_date) VALUES (?, ?, ?, ?, ?, ?)",
                           (self.cust_tc_var.get(), name, phone, self.cust_address_var.get(), email, reg_date))
            conn.commit()
            messagebox.showinfo("Başarılı", "Müşteri başarıyla eklendi!")
            self.clear_customer_fields()
            self.load_customers()
            self.load_customer_dropdown()
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            conn.close()

    def update_customer(self):
        selected = self.cust_tree.selection()
        if not selected:
            messagebox.showwarning("Uyarı", "Lütfen güncellenecek müşteriyi seçin.")
            return
        
        item = self.cust_tree.item(selected[0])
        cust_id = item['values'][0]
        
        name = self.cust_name_var.get()
        phone = self.cust_phone_var.get()
        email = self.cust_email_var.get()

        if not name:
            messagebox.showerror("Hata", "Ad Soyad gereklidir!")
            return

        if not self.validate_phone(phone):
            messagebox.showerror("Hata", "Geçersiz Telefon Numarası! En az 10 haneli olmalıdır.")
            return

        if not self.validate_email(email):
            messagebox.showerror("Hata", "Geçersiz E-posta Adresi!")
            return
            
        try:
            reg_date = self.normalize_date(self.cust_reg_date_var.get())
        except ValueError as e:
            messagebox.showerror("Hata", str(e))
            return

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE customers 
                SET tc_no=?, full_name=?, phone=?, address=?, email=?, registration_date=?
                WHERE id=?
            """, (self.cust_tc_var.get(), name, phone, self.cust_address_var.get(), email, reg_date, cust_id))
            conn.commit()
            messagebox.showinfo("Başarılı", "Müşteri başarıyla güncellendi!")
            self.clear_customer_fields()
            self.load_customers()
            self.load_customer_dropdown()
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            conn.close()

    def load_customers(self):
        for row in self.cust_tree.get_children():
            self.cust_tree.delete(row)
        
        search_term = self.cust_search_var.get().lower()
        start_date_str = self.cust_filter_start_date.get()
        end_date_str = self.cust_filter_end_date.get()

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query = "SELECT id, tc_no, full_name, phone, email, registration_date, address FROM customers WHERE 1=1"
        params = []

        # Date Filter
        if start_date_str:
            try:
                s_date = self.normalize_date(start_date_str)
                query += " AND registration_date >= ?"
                params.append(s_date)
            except ValueError:
                pass # Ignore invalid filter date

        if end_date_str:
            try:
                e_date = self.normalize_date(end_date_str)
                query += " AND registration_date <= ?"
                params.append(e_date)
            except ValueError:
                pass

        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        for row in rows:
            # row: id, tc, name, phone, email, reg_date, address
            if search_term:
                match = False
                for field in row:
                    if field and search_term in str(field).lower():
                        match = True
                        break
                if not match:
                    continue
            
            display_row = list(row)
            if display_row[5] is None:
                display_row[5] = ""
            
            self.cust_tree.insert("", tk.END, values=display_row)
        conn.close()

    def export_customers_to_csv(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Dosyası", "*.csv"), ("Tüm Dosyalar", "*.*")], title="Müşteri Listesini Kaydet")
        if not file_path:
            return

        try:
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';') # Semicolon is better for Excel in some regions
                # Headers
                writer.writerow(["ID", "TC Kimlik No", "Ad Soyad", "Telefon", "E-posta", "Kayıt Tarihi", "Adres"])
                
                # Data from Treeview
                for row_id in self.cust_tree.get_children():
                    row = self.cust_tree.item(row_id)['values']
                    writer.writerow(row)
            
            messagebox.showinfo("Başarılı", f"Müşteri listesi başarıyla kaydedildi:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya kaydedilirken hata oluştu:\n{str(e)}")

    def clear_customer_fields(self):
        self.cust_tc_var.set("")
        self.cust_name_var.set("")
        self.cust_phone_var.set("")
        self.cust_email_var.set("")
        self.cust_address_var.set("")
        self.cust_reg_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.cust_tree.selection_remove(self.cust_tree.selection())

    def clear_customer_filters(self):
        self.cust_search_var.set("")
        self.cust_filter_start_date.set("")
        self.cust_filter_end_date.set("")
        self.load_customers()

    def on_customer_select(self, event):
        selected = self.cust_tree.selection()
        if not selected:
            return
        
        item = self.cust_tree.item(selected[0])
        values = item['values']
        
        # Populate fields
        self.cust_tc_var.set(values[1])
        self.cust_name_var.set(values[2])
        self.cust_phone_var.set(values[3])
        self.cust_email_var.set(values[4])
        self.cust_reg_date_var.set(values[5])
        self.cust_address_var.set(values[6])

        # Show Balance
        cust_id = values[0]
        self.show_customer_balance(cust_id, values[2])

    def show_customer_balance(self, cust_id, cust_name):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Calculate Income
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE customer_id=? AND type='Gelir'", (cust_id,))
        income = cursor.fetchone()[0] or 0.0
        
        # Calculate Expense
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE customer_id=? AND type='Gider'", (cust_id,))
        expense = cursor.fetchone()[0] or 0.0
        
        conn.close()
        
        balance = income - expense
        
        # Close existing balance windows if any
        if hasattr(self, 'balance_window') and self.balance_window.winfo_exists():
            self.balance_window.destroy()

        self.balance_window = tk.Toplevel(self)
        self.balance_window.title(f"Bakiye: {cust_name}")
        self.balance_window.geometry("300x150")
        
        ttk.Label(self.balance_window, text=f"Müşteri: {cust_name}", font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Label(self.balance_window, text=f"Toplam Gelir: {income:.2f}", foreground="green").pack()
        ttk.Label(self.balance_window, text=f"Toplam Gider: {expense:.2f}", foreground="red").pack()
        ttk.Label(self.balance_window, text=f"Net Bakiye: {balance:.2f}", font=("Arial", 10, "bold")).pack(pady=10)


    # ==========================================
    # Tab 2: Financial Transactions (Finansal İşlemler)
    # ==========================================
    def create_transaction_tab(self):
        self.tab_transactions = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_transactions, text="Finansal İşlemler")

        form_frame = ttk.LabelFrame(self.tab_transactions, text="Yeni İşlem", padding=20)
        form_frame.pack(padx=20, pady=20, fill=tk.BOTH)

        # Customer Selection with Search
        ttk.Label(form_frame, text="Müşteri Ara & Seç:").grid(row=0, column=0, padx=5, pady=10, sticky=tk.W)
        ttk.Label(form_frame, text="(Ad, TC veya Tel ile arayın)").grid(row=0, column=1, padx=5, pady=0, sticky=tk.W)
        
        # Search box for filtering dropdown
        self.trans_cust_search_var = tk.StringVar()
        self.trans_cust_search_var.trace("w", self.filter_customer_dropdown)
        ttk.Entry(form_frame, textvariable=self.trans_cust_search_var, width=20).grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        
        self.trans_customer_var = tk.StringVar()
        self.trans_customer_cb = ttk.Combobox(form_frame, textvariable=self.trans_customer_var, state="readonly", width=50)
        self.trans_customer_cb.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W)
        
        self.customer_map = {} # To store "Display Name" -> id mapping
        self.all_customer_items = [] # To store all display strings for filtering
        self.load_customer_dropdown()

        # Type Dropdown
        ttk.Label(form_frame, text="Tür:").grid(row=2, column=0, padx=5, pady=10, sticky=tk.W)
        self.trans_type_var = tk.StringVar()
        self.trans_type_cb = ttk.Combobox(form_frame, textvariable=self.trans_type_var, state="readonly", values=["Gelir", "Gider"])
        self.trans_type_cb.grid(row=2, column=1, columnspan=2, padx=5, pady=10, sticky=tk.W)
        self.trans_type_cb.current(0)

        # Amount
        ttk.Label(form_frame, text="Tutar:").grid(row=3, column=0, padx=5, pady=10, sticky=tk.W)
        self.trans_amount_var = tk.DoubleVar()
        ttk.Entry(form_frame, textvariable=self.trans_amount_var).grid(row=3, column=1, columnspan=2, padx=5, pady=10, sticky=tk.W)

        # Date
        ttk.Label(form_frame, text="Tarih (YYYY-AA-GG):").grid(row=4, column=0, padx=5, pady=10, sticky=tk.W)
        self.trans_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(form_frame, textvariable=self.trans_date_var).grid(row=4, column=1, columnspan=2, padx=5, pady=10, sticky=tk.W)

        # Status
        ttk.Label(form_frame, text="Durum:").grid(row=5, column=0, padx=5, pady=10, sticky=tk.W)
        self.trans_status_var = tk.StringVar(value="Ödendi")
        self.trans_status_cb = ttk.Combobox(form_frame, textvariable=self.trans_status_var, state="readonly", values=["Ödendi", "Ödenmedi"])
        self.trans_status_cb.grid(row=5, column=1, columnspan=2, padx=5, pady=10, sticky=tk.W)

        # Description
        ttk.Label(form_frame, text="Açıklama:").grid(row=6, column=0, padx=5, pady=10, sticky=tk.W)
        self.trans_desc_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.trans_desc_var, width=40).grid(row=6, column=1, columnspan=2, padx=5, pady=10, sticky=tk.W)

        # Submit Button
        ttk.Button(form_frame, text="İşlemi Kaydet", command=self.save_transaction).grid(row=7, column=0, columnspan=3, pady=20)

    def load_customer_dropdown(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name, tc_no, phone FROM customers")
        rows = cursor.fetchall()
        conn.close()
        
        self.customer_map = {}
        self.all_customer_items = []
        
        for row in rows:
            c_id, name, tc, phone = row
            # Create a rich display string
            display_str = f"{name} | TC: {tc or '-'} | Tel: {phone or '-'}"
            self.customer_map[display_str] = c_id
            self.all_customer_items.append(display_str)
            
        self.trans_customer_cb['values'] = self.all_customer_items

    def filter_customer_dropdown(self, *args):
        search_term = self.trans_cust_search_var.get().lower()
        if search_term:
            # Search in the rich display string (which covers Name, TC, and Phone)
            filtered_items = [item for item in self.all_customer_items if search_term in item.lower()]
            self.trans_customer_cb['values'] = filtered_items
            if filtered_items:
                self.trans_customer_cb.current(0)
        else:
            self.trans_customer_cb['values'] = self.all_customer_items

    def save_transaction(self):
        selected_display_str = self.trans_customer_var.get()
        trans_type = self.trans_type_var.get()
        try:
            amount = float(self.trans_amount_var.get())
        except ValueError:
            messagebox.showerror("Hata", "Geçersiz Tutar")
            return
            
        try:
            date = self.normalize_date(self.trans_date_var.get())
        except ValueError as e:
            messagebox.showerror("Hata", str(e))
            return
            
        desc = self.trans_desc_var.get()
        status = self.trans_status_var.get()

        if not selected_display_str:
            messagebox.showerror("Hata", "Lütfen bir müşteri seçin")
            return
        
        cust_id = self.customer_map.get(selected_display_str)
        if not cust_id:
             messagebox.showerror("Hata", "Seçilen müşteri bulunamadı. Lütfen listeden seçin.")
             return

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO transactions (customer_id, type, amount, date, description, payment_status) VALUES (?, ?, ?, ?, ?, ?)",
                           (cust_id, trans_type, amount, date, desc, status))
            conn.commit()
            messagebox.showinfo("Başarılı", "İşlem Kaydedildi")
            
            # Reset fields
            self.trans_amount_var.set(0.0)
            self.trans_desc_var.set("")
            self.trans_cust_search_var.set("") # Clear search
            self.trans_customer_cb.set("") # Clear selection
            self.trans_status_var.set("Ödendi")
            
            # Refresh reports
            self.filter_reports()
            
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            conn.close()


    # ==========================================
    # Tab 3: Reports & Analysis (Raporlar & Analiz)
    # ==========================================
    def create_report_tab(self):
        self.tab_reports = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_reports, text="Raporlar & Analiz")

        # Filters
        filter_frame = ttk.LabelFrame(self.tab_reports, text="Filtreler", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(filter_frame, text="Başlangıç Tarihi:").pack(side=tk.LEFT, padx=5)
        self.start_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-01")) # Default to 1st of current month
        ttk.Entry(filter_frame, textvariable=self.start_date_var, width=12).pack(side=tk.LEFT, padx=5)

        ttk.Label(filter_frame, text="Bitiş Tarihi:").pack(side=tk.LEFT, padx=5)
        self.end_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(filter_frame, textvariable=self.end_date_var, width=12).pack(side=tk.LEFT, padx=5)

        ttk.Label(filter_frame, text="İşlem Türü:").pack(side=tk.LEFT, padx=5)
        self.report_type_var = tk.StringVar(value="Tümü")
        self.report_type_cb = ttk.Combobox(filter_frame, textvariable=self.report_type_var, state="readonly", width=10, values=["Tümü", "Gelir", "Gider"])
        self.report_type_cb.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(filter_frame, text="Ara:").pack(side=tk.LEFT, padx=5)
        self.report_search_var = tk.StringVar()
        self.report_search_var.trace("w", lambda name, index, mode: self.filter_reports())
        ttk.Entry(filter_frame, textvariable=self.report_search_var, width=15).pack(side=tk.LEFT, padx=5)

        ttk.Button(filter_frame, text="Filtrele", command=self.filter_reports).pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_frame, text="Filtreleri Temizle", command=self.clear_report_filters).pack(side=tk.LEFT, padx=5)
        # Toggle button removed from main view as requested/implied to be in modal, 
        # but keeping it here is also fine for quick access. 
        # User said "hatta durumu değiştiri oraya koyabiliriz", implying moving it, 
        # but having it in both places or just modal is fine. 
        # Let's keep it here for quick access AND add to modal.
        ttk.Button(filter_frame, text="Durumu Değiştir", command=self.toggle_payment_status).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="Raporu Excel'e Aktar", command=self.export_report_to_csv).pack(side=tk.RIGHT, padx=5)

        # Data Grid Frame
        tree_frame = ttk.Frame(self.tab_reports)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.report_tree = ttk.Treeview(tree_frame, columns=("id", "date", "customer", "type", "amount", "desc", "status"), show="headings")
        
        columns = ("id", "date", "customer", "type", "amount", "desc", "status")
        headers = {"id": "ID", "date": "Tarih", "customer": "Müşteri", "type": "Tür", "amount": "Tutar", "desc": "Açıklama", "status": "Durum"}
        
        for col in columns:
            self.report_tree.heading(col, text=headers[col], command=lambda c=col: self.sort_treeview(self.report_tree, c, False))

        self.report_tree.column("id", width=0, stretch=tk.NO) # Hidden ID column
        self.report_tree.column("date", width=100)
        self.report_tree.column("customer", width=150)
        self.report_tree.column("type", width=80)
        self.report_tree.column("amount", width=100)
        self.report_tree.column("desc", width=250)
        self.report_tree.column("status", width=100)

        # Tags for coloring
        self.report_tree.tag_configure("Gelir", foreground="green")
        self.report_tree.tag_configure("Gider", foreground="red")
        self.report_tree.tag_configure("Ödenmedi", background="#FFD700") # Gold/Orange for unpaid

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.report_tree.yview)
        self.report_tree.configure(yscroll=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Bind Double Click
        self.report_tree.bind("<Double-1>", self.show_transaction_details)

        # Summary Footer
        self.summary_frame = ttk.Frame(self.tab_reports, padding=10)
        self.summary_frame.pack(fill=tk.X)
        
        self.lbl_total_income = ttk.Label(self.summary_frame, text="Toplam Gelir: 0.00", font=("Arial", 10, "bold"), foreground="green")
        self.lbl_total_income.pack(side=tk.LEFT, padx=20)
        
        self.lbl_total_expense = ttk.Label(self.summary_frame, text="Toplam Gider: 0.00", font=("Arial", 10, "bold"), foreground="red")
        self.lbl_total_expense.pack(side=tk.LEFT, padx=20)
        
        self.lbl_net_profit = ttk.Label(self.summary_frame, text="NET KÂR: 0.00", font=("Arial", 12, "bold"))
        self.lbl_net_profit.pack(side=tk.RIGHT, padx=20)

        # Initial load
        self.after(100, self.filter_reports) # Delay slightly to ensure DB is ready

    def clear_report_filters(self):
        self.start_date_var.set(datetime.now().strftime("%Y-%m-01"))
        self.end_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.report_type_var.set("Tümü")
        self.report_search_var.set("")
        self.filter_reports()

    def export_report_to_csv(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Dosyası", "*.csv"), ("Tüm Dosyalar", "*.*")], title="Raporu Kaydet")
        if not file_path:
            return

        try:
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                # Headers
                writer.writerow(["ID", "Tarih", "Müşteri", "Tür", "Tutar", "Açıklama", "Durum"])
                
                # Data from Treeview
                for row_id in self.report_tree.get_children():
                    row = self.report_tree.item(row_id)['values']
                    writer.writerow(row)
            
            messagebox.showinfo("Başarılı", f"Rapor başarıyla kaydedildi:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya kaydedilirken hata oluştu:\n{str(e)}")

    def toggle_payment_status(self, trans_id=None):
        # If trans_id is provided, use it. Otherwise get from selection.
        if trans_id is None:
            selected = self.report_tree.selection()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen durumu değiştirilecek işlemi seçin.")
                return
            item = self.report_tree.item(selected[0])
            trans_id = item['values'][0]
            current_status = item['values'][6]
        else:
            # Need to fetch current status from DB if passed directly
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT payment_status FROM transactions WHERE id=?", (trans_id,))
            current_status = cursor.fetchone()[0]
            conn.close()

        new_status = "Ödenmedi" if current_status == "Ödendi" else "Ödendi"
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE transactions SET payment_status=? WHERE id=?", (new_status, trans_id))
            conn.commit()
            self.filter_reports() # Refresh list
            return new_status # Return new status for modal update
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            conn.close()

    def show_transaction_details(self, event):
        selected = self.report_tree.selection()
        if not selected:
            return
        
        item = self.report_tree.item(selected[0])
        trans_id = item['values'][0]
        
        # Fetch full details
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.id, t.date, t.type, t.amount, t.description, t.payment_status,
                   c.full_name, c.tc_no, c.phone, c.email, c.address
            FROM transactions t
            JOIN customers c ON t.customer_id = c.id
            WHERE t.id = ?
        """, (trans_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return

        t_id, date, t_type, amount, desc, status, name, tc, phone, email, address = row

        # Create Modal
        detail_win = tk.Toplevel(self)
        detail_win.title("İşlem Detayı")
        detail_win.geometry("400x600")
        
        # Style
        lbl_font = ("Arial", 10, "bold")
        val_font = ("Arial", 10)
        
        # Customer Info Section
        info_frame = ttk.LabelFrame(detail_win, text="Müşteri Bilgileri", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(info_frame, text="Ad Soyad:", font=lbl_font).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=name, font=val_font).grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="TC No:", font=lbl_font).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=tc or "-", font=val_font).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Telefon:", font=lbl_font).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=phone or "-", font=val_font).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="E-posta:", font=lbl_font).grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=email or "-", font=val_font).grid(row=3, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Adres:", font=lbl_font).grid(row=4, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=address or "-", font=val_font, wraplength=200).grid(row=4, column=1, sticky=tk.W, pady=2)

        # Transaction Info Section
        trans_frame = ttk.LabelFrame(detail_win, text="İşlem Bilgileri", padding=10)
        trans_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(trans_frame, text="Tarih:", font=lbl_font).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(trans_frame, text=date, font=val_font).grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(trans_frame, text="Tür:", font=lbl_font).grid(row=1, column=0, sticky=tk.W, pady=2)
        type_color = "green" if t_type == "Gelir" else "red"
        ttk.Label(trans_frame, text=t_type, font=val_font, foreground=type_color).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(trans_frame, text="Tutar:", font=lbl_font).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(trans_frame, text=f"{amount:.2f}", font=val_font).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(trans_frame, text="Açıklama:", font=lbl_font).grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Label(trans_frame, text=desc or "-", font=val_font, wraplength=200).grid(row=3, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(trans_frame, text="Durum:", font=lbl_font).grid(row=4, column=0, sticky=tk.W, pady=2)
        self.status_lbl = ttk.Label(trans_frame, text=status, font=("Arial", 11, "bold"))
        self.status_lbl.grid(row=4, column=1, sticky=tk.W, pady=2)
        
        if status == "Ödenmedi":
            self.status_lbl.config(foreground="orange")
        else:
            self.status_lbl.config(foreground="green")

        # Actions
        btn_frame = ttk.Frame(detail_win, padding=20)
        btn_frame.pack(fill=tk.X)
        
        def update_status_in_modal():
            new_s = self.toggle_payment_status(t_id)
            if new_s:
                self.status_lbl.config(text=new_s)
                if new_s == "Ödenmedi":
                    self.status_lbl.config(foreground="orange")
                else:
                    self.status_lbl.config(foreground="green")

        ttk.Button(btn_frame, text="Durumu Değiştir (Ödendi/Ödenmedi)", command=update_status_in_modal).pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Kapat", command=detail_win.destroy).pack(fill=tk.X, pady=5)


    def filter_reports(self):
        # clear tree
        for row in self.report_tree.get_children():
            self.report_tree.delete(row)
            
        # Normalize filter dates
        try:
            start_date = self.normalize_date(self.start_date_var.get())
            end_date = self.normalize_date(self.end_date_var.get())
        except ValueError:
            # If dates are invalid, maybe show all or just return?
            # Let's just return to avoid crashing, user sees empty list
            return

        type_filter = self.report_type_var.get()
        search_term = self.report_search_var.get().lower()
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        query = """
            SELECT t.id, t.date, c.full_name, t.type, t.amount, t.description, t.payment_status, c.tc_no, c.phone, c.email, c.address
            FROM transactions t
            JOIN customers c ON t.customer_id = c.id
            WHERE t.date BETWEEN ? AND ?
        """
        params = [start_date, end_date]
        
        if type_filter != "Tümü":
            query += " AND t.type = ?"
            params.append(type_filter)
            
        query += " ORDER BY t.date DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        total_income = 0.0
        total_expense = 0.0
        
        for row in rows:
            # row: id, date, name, type, amount, desc, status, tc, phone, email, address
            t_id, date, name, t_type, amount, desc, status, tc, phone, email, address = row
            
            # Search Filter
            if search_term:
                # Search in all customer fields + description + amount + status
                searchable_text = f"{name} {tc} {phone} {email} {address} {desc} {amount} {status}".lower()
                if search_term not in searchable_text:
                    continue
            
            if t_type == "Gelir":
                total_income += amount
            else:
                total_expense += amount
            
            # Determine tags
            tags = [t_type]
            if status == "Ödenmedi":
                tags.append("Ödenmedi")

            self.report_tree.insert("", tk.END, values=(t_id, date, name, t_type, amount, desc, status), tags=tuple(tags))
            
        conn.close()
        
        # Update Summary
        self.lbl_total_income.config(text=f"Toplam Gelir: {total_income:.2f}")
        self.lbl_total_expense.config(text=f"Toplam Gider: {total_expense:.2f}")
        
        net = total_income - total_expense
        color = "green" if net >= 0 else "red"
        self.lbl_net_profit.config(text=f"NET KÂR: {net:.2f}", foreground=color)

if __name__ == "__main__":
    app = BerrinOptikApp()
    app.mainloop()
