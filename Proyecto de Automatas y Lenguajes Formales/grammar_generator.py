import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sqlite3
import random
import string
import re
import unicodedata
from datetime import datetime

class GrammarGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Palabras con Gramáticas")
        self.root.geometry("1000x800")

        # Inicializar base de datos
        self.init_database()

        # Configurar estilo
        style = ttk.Style()
        style.theme_use('clam')

        # Frame principal
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # Título
        title_label = ttk.Label(
            main_frame,
            text=" Generador de Palabras con Gramáticas Formales",
            font=('Arial', 16, 'bold')
        )
        title_label.grid(row=0, column=0, pady=10)

        # Frame de selección de gramática
        grammar_frame = ttk.LabelFrame(main_frame, text="Seleccionar Gramática", padding="10")
        grammar_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        grammar_frame.columnconfigure(1, weight=1)

        ttk.Label(grammar_frame, text="Tipo de Gramática:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)

        self.grammar_var = tk.StringVar()
        self.grammar_combo = ttk.Combobox(
            grammar_frame, textvariable=self.grammar_var, state='readonly', width=40, font=('Arial', 10)
        )
        self.grammar_combo['values'] = [
            "Contraseñas Seguras",
            "Correos Electrónicos",
            "Direcciones Físicas",
            "Nombres de Usuario",
            "Números de Teléfono",
            "URLs de Sitios Web",
            "Códigos de Producto"
        ]
        self.grammar_combo.current(0)
        self.grammar_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.grammar_combo.bind('<<ComboboxSelected>>', self.on_grammar_change)

        # Frame de descripción
        self.description_frame = ttk.LabelFrame(grammar_frame, text="Descripción de la Gramática", padding="10")
        self.description_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.description_text = tk.Text(self.description_frame, height=4, width=80, wrap=tk.WORD, font=('Arial', 9), state='disabled')
        self.description_text.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Frame de opciones
        options_frame = ttk.LabelFrame(grammar_frame, text="Opciones de Generación", padding="10")
        options_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        for c in range(4):
            options_frame.columnconfigure(c, weight=1)

        ttk.Label(options_frame, text="Cantidad a generar:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.quantity_var = tk.IntVar(value=10)
        quantity_spin = ttk.Spinbox(options_frame, from_=1, to=100, textvariable=self.quantity_var, width=10)
        quantity_spin.grid(row=0, column=1, sticky=tk.W, padx=5)

        # --- Campo de nombre (solo visible para Correos) ---
        self.person_name_var = tk.StringVar(value="")
        self.name_label = ttk.Label(options_frame, text="Nombre completo (solo para correos):")
        self.name_entry = ttk.Entry(options_frame, textvariable=self.person_name_var, width=35)
        # Los colocamos, pero ocultos por defecto (según gramática seleccionada)
        self.name_label.grid(row=1, column=0, sticky=tk.W, padx=5, pady=(8,0))
        self.name_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=(8,0))

        # Botones de acción
        btn_frame = ttk.Frame(options_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text=" Generar", command=self.generate_words).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=" Guardar en BD", command=self.save_to_database).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=" Ver Historial", command=self.show_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=" Limpiar", command=self.clear_results).pack(side=tk.LEFT, padx=5)

        # Frame de resultados
        results_frame = ttk.LabelFrame(main_frame, text="Palabras Generadas", padding="10")
        results_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)

        self.results_text = scrolledtext.ScrolledText(results_frame, height=20, width=90, wrap=tk.WORD, font=('Consolas', 10))
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        # Configurar tags
        self.results_text.tag_configure("header", font=('Arial', 11, 'bold'), foreground="blue")
        self.results_text.tag_configure("generated", font=('Consolas', 10), foreground="green")

        # Mostrar información inicial
        self.on_grammar_change()

    def init_database(self):
        """Inicializar base de datos SQLite"""
        self.conn = sqlite3.connect('grammar_generator.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS generated_words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grammar_type TEXT NOT NULL,
                word TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()

    def on_grammar_change(self, event=None):
        """Actualizar descripción y visibilidad del campo de nombre según gramática."""
        grammar_type = self.grammar_var.get()
        self.show_grammar_info_text(grammar_type)
        # Mostrar/ocultar campo nombre
        if grammar_type == "Correos Electrónicos":
            # Asegurar que estén visibles
            self.name_label.grid()  # ya posicionados
            self.name_entry.grid()
        else:
            # Ocultar widgets del nombre
            self.name_label.grid_remove()
            self.name_entry.grid_remove()

    def show_grammar_info_text(self, grammar_type):
        descriptions = {
            "Contraseñas Seguras": (
                """
Gramática para generar contraseñas seguras:
• Combina letras mayúsculas, minúsculas, números y símbolos especiales
• Longitud entre 12-16 caracteres
• Cumple con estándares de seguridad modernos
"""
            ),
            "Correos Electrónicos": (
                """
Gramática para generar correos electrónicos válidos:
• Formato: usuario@dominio.extension
• Dominios populares (gmail, yahoo, outlook, etc.)
• Si ingresas un nombre completo, se generan correos con ese nombre
"""
            ),
            "Direcciones Físicas": (
                """
Gramática para generar direcciones físicas en Guatemala:
• Formato: [Calle/Avenida] [Número]-[Número], Zona [Número], [Ciudad]
• Incluye ciudades principales de Guatemala
• Estructura realista
"""
            ),
            "Nombres de Usuario": (
                """
Gramática para generar nombres de usuario:
• Combina nombres, apellidos y números
• Longitud entre 6-15 caracteres
"""
            ),
            "Números de Teléfono": (
                """
Gramática para generar números telefónicos guatemaltecos:
• 8 dígitos, códigos de área válidos
"""
            ),
            "URLs de Sitios Web": (
                """
Gramática para generar URLs:
• Formato: https://www.[nombre].[dominio]
• Extensiones comunes (.com, .net, .org, .gt, .io)
"""
            ),
            "Códigos de Producto": (
                """
Gramática para generar códigos de producto:
• Formato: [Categoría]-[Año]-[Secuencia]
• Categorías: ELEC, CLOTH, FOOD, TECH, HOME
"""
            ),
        }
        description = descriptions.get(grammar_type, "Seleccione una gramática")
        self.description_text.config(state='normal')
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(1.0, description)
        self.description_text.config(state='disabled')

    # ------------------------ EMAIL por nombre ------------------------
    def _normalize_name_tokens(self, full_name: str):
        """Devuelve tokens del nombre sin acentos ni símbolos (solo a-z0-9)."""
        if not full_name:
            return []
        s = unicodedata.normalize('NFKD', full_name)
        s = ''.join(c for c in s if not unicodedata.combining(c))
        tokens = []
        for t in s.strip().lower().split():
            t = re.sub(r'[^a-z0-9]', '', t)
            if t:
                tokens.append(t)
        return tokens

    def _build_email_local_parts(self, tokens):
        """Crea variantes del 'local-part' (antes de @) a partir de tokens del nombre."""
        if not tokens:
            return []
        first = tokens[0]
        last = tokens[-1] if len(tokens) > 1 else ''
        middles = tokens[1:-1] if len(tokens) > 2 else []

        middle_initials = ''.join(m[0] for m in middles) if middles else ''
        initials_all = ''.join(tok[0] for tok in tokens if tok)

        candidates = [
            f"{first}.{last}" if last else first,
            f"{first}{last}",
            f"{first}_{last}" if last else first,
            f"{first[0]}{last}" if last else first,
            f"{first}.{middle_initials}{last}" if middle_initials and last else (f"{first}.{last}" if last else first),
            f"{initials_all}.{last}" if last else initials_all,
            f"{first}{last}{str(random.randint(1,9999))}",
        ]

        clean = []
        for c in candidates:
            c = re.sub(r'[._]{2,}', '.', c)
            c = c.strip('._')
            if c and c not in clean:
                clean.append(c)
        return clean
    # ------------------------------------------------------------------------------

    def generate_password(self):
        length = random.randint(12, 16)
        chars = string.ascii_letters + string.digits + "!@#$%&*"
        password = [
            random.choice(string.ascii_uppercase),
            random.choice(string.ascii_lowercase),
            random.choice(string.digits),
            random.choice("!@#$%&*")
        ]
        password += [random.choice(chars) for _ in range(length - 4)]
        random.shuffle(password)
        return ''.join(password)

    def generate_email(self, person_full_name: str = None, preferred_domain: str = None):
        """Generar correo electrónico; si se da nombre, lo usa para el local-part."""
        dominios = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']
        if person_full_name and person_full_name.strip():
            tokens = self._normalize_name_tokens(person_full_name)
            if tokens:
                local_candidates = self._build_email_local_parts(tokens)
                local = random.choice(local_candidates)
                dominio = preferred_domain if preferred_domain else random.choice(dominios)
                return f"{local}@{dominio}"
        # Aleatorio (comportamiento original)
        nombres = ['juan', 'maria', 'carlos', 'ana', 'luis', 'sofia', 'pedro', 'laura', 'diego', 'carmen', 'jose', 'elena']
        apellidos = ['garcia', 'rodriguez', 'lopez', 'martinez', 'gonzalez', 'perez', 'sanchez', 'ramirez', 'torres', 'flores']
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        numero = random.randint(1, 999)
        dominio = random.choice(dominios)
        formats = [
            f"{nombre}.{apellido}@{dominio}",
            f"{nombre}{apellido}{numero}@{dominio}",
            f"{nombre}_{numero}@{dominio}",
            f"{nombre[0]}{apellido}@{dominio}"
        ]
        return random.choice(formats)

    def generate_address(self):
        calles = ['Calle', 'Avenida', 'Boulevard']
        ciudades = ['Guatemala', 'Mixco', 'Villa Nueva', 'Quetzaltenango', 'Escuintla', 'Cobán', 'Huehuetenango', 'Antigua Guatemala']
        calle = random.choice(calles)
        num1 = random.randint(1, 25)
        num2 = random.randint(1, 99)
        zona = random.randint(1, 21)
        ciudad = random.choice(ciudades)
        return f"{calle} {num1}-{num2}, Zona {zona}, {ciudad}"

    def generate_username(self):
        nombres = ['alex', 'max', 'sam', 'chris', 'jordan', 'taylor', 'morgan', 'casey']
        apellidos = ['smith', 'jones', 'brown', 'davis', 'wilson', 'moore', 'taylor']
        formats = [
            f"{random.choice(nombres)}{random.randint(100, 9999)}",
            f"{random.choice(nombres)}_{random.choice(apellidos)}",
            f"{random.choice(nombres)}{random.choice(apellidos)[:3]}"
        ]
        return random.choice(formats)

    def generate_phone(self):
        codigos = ['2', '3', '4', '5', '6', '7']
        codigo = random.choice(codigos)
        num1 = random.randint(1000, 9999)
        num2 = random.randint(1000, 9999)
        return f"{codigo}{num1}{num2}"

    def generate_url(self):
        nombres = ['tech', 'shop', 'news', 'blog', 'store', 'info', 'web', 'site', 'online', 'digital', 'market', 'cloud']
        palabras = ['hub', 'zone', 'world', 'pro', 'express', 'plus', 'central', 'group']
        dominios = ['.com', '.net', '.org', '.gt', '.io']
        nombre = random.choice(nombres) + random.choice(palabras)
        dominio = random.choice(dominios)
        return f"https://www.{nombre}{dominio}"

    def generate_product_code(self):
        categorias = ['ELEC', 'CLOTH', 'FOOD', 'TECH', 'HOME']
        year = random.randint(2020, 2025)
        secuencia = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"{random.choice(categorias)}-{year}-{secuencia}"

    def generate_words(self):
        grammar_type = self.grammar_var.get()
        quantity = self.quantity_var.get()

        generators = {
            "Contraseñas Seguras": self.generate_password,
            "Correos Electrónicos": lambda: self.generate_email(self.person_name_var.get().strip() or None),
            "Direcciones Físicas": self.generate_address,
            "Nombres de Usuario": self.generate_username,
            "Números de Teléfono": self.generate_phone,
            "URLs de Sitios Web": self.generate_url,
            "Códigos de Producto": self.generate_product_code,
        }

        generator = generators.get(grammar_type)
        if not generator:
            messagebox.showerror("Error", "Gramática no válida")
            return

        # Generar palabras (evitando duplicados en la misma tanda)
        self.generated_words = []
        seen = set()
        attempts = 0
        while len(self.generated_words) < quantity and attempts < quantity * 10:
            attempts += 1
            word = generator()
            if word not in seen:
                self.generated_words.append(word)
                seen.add(word)

        # Mostrar resultados
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"═══ {grammar_type} ═══\n", "header")
        self.results_text.insert(tk.END, f"Generadas: {len(self.generated_words)} | Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n", "header")
        for i, word in enumerate(self.generated_words, 1):
            self.results_text.insert(tk.END, f"{i:3d}. {word}\n", "generated")

        messagebox.showinfo("Éxito", f"Se generaron {len(self.generated_words)} palabras correctamente")

    def save_to_database(self):
        if not hasattr(self, 'generated_words') or not self.generated_words:
            messagebox.showwarning("Advertencia", "No hay palabras generadas para guardar")
            return
        grammar_type = self.grammar_var.get()
        try:
            for word in self.generated_words:
                self.cursor.execute(
                    'INSERT INTO generated_words (grammar_type, word) VALUES (?, ?)',
                    (grammar_type, word)
                )
            self.conn.commit()
            messagebox.showinfo("Éxito", f"Se guardaron {len(self.generated_words)} palabras en la base de datos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar en la base de datos:\n{str(e)}")

    def show_history(self):
        history_window = tk.Toplevel(self.root)
        history_window.title("Historial de Palabras Generadas")
        history_window.geometry("800x600")

        frame = ttk.Frame(history_window, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        history_window.columnconfigure(0, weight=1)
        history_window.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        ttk.Label(frame, text=" Historial de Generaciones", font=('Arial', 14, 'bold')).grid(row=0, column=0, pady=10)

        tree_frame = ttk.Frame(frame)
        tree_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")

        tree = ttk.Treeview(tree_frame, columns=("ID", "Tipo", "Palabra", "Fecha"), show="headings", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)

        tree.heading("ID", text="ID")
        tree.heading("Tipo", text="Tipo de Gramática")
        tree.heading("Palabra", text="Palabra Generada")
        tree.heading("Fecha", text="Fecha y Hora")

        tree.column("ID", width=60, anchor="center")
        tree.column("Tipo", width=200)
        tree.column("Palabra", width=300)
        tree.column("Fecha", width=200)

        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        hsb.grid(row=1, column=0, sticky=(tk.W, tk.E))

        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        try:
            self.cursor.execute('SELECT * FROM generated_words ORDER BY timestamp DESC LIMIT 500')
            rows = self.cursor.fetchall()
            for row in rows:
                tree.insert("", tk.END, values=row)
            if not rows:
                messagebox.showinfo("Información", "No hay palabras guardadas en la base de datos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar historial:\n{str(e)}")

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, pady=10)
        ttk.Button(btn_frame, text=" Actualizar", command=lambda: self.refresh_history(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=" Limpiar Historial", command=lambda: self.clear_history(tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=" Cerrar", command=history_window.destroy).pack(side=tk.LEFT, padx=5)

    def refresh_history(self, tree):
        for item in tree.get_children():
            tree.delete(item)
        try:
            self.cursor.execute('SELECT * FROM generated_words ORDER BY timestamp DESC LIMIT 500')
            rows = self.cursor.fetchall()
            for row in rows:
                tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar:\n{str(e)}")

    def clear_history(self, tree):
        result = messagebox.askyesno(
            "Confirmar", 
            "¿Está seguro de eliminar todo el historial?\n\n"
            "Esto eliminará todos los registros y reiniciará los IDs desde 1."
        )
        if result:
            try:
                # Eliminar todos los registros
                self.cursor.execute('DELETE FROM generated_words')
                # Reiniciar el contador de IDs (método 1)
                self.cursor.execute('DELETE FROM sqlite_sequence WHERE name="generated_words"')
                # Método alternativo más agresivo (por si acaso)
                self.cursor.execute('UPDATE sqlite_sequence SET seq = 0 WHERE name="generated_words"')
                self.conn.commit()
                
                # Verificar que se reinició correctamente
                self.cursor.execute('SELECT seq FROM sqlite_sequence WHERE name="generated_words"')
                result_check = self.cursor.fetchone()
                
                self.refresh_history(tree)
                
                if result_check:
                    messagebox.showinfo("Éxito", f"Historial eliminado correctamente.\nContador de ID reiniciado.")
                else:
                    messagebox.showinfo("Éxito", f"Historial eliminado correctamente.\nLos nuevos registros comenzarán desde ID 1.")
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar historial:\n{str(e)}")

    def clear_results(self):
        self.results_text.delete(1.0, tk.END)
        if hasattr(self, 'generated_words'):
            delattr(self, 'generated_words')

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = GrammarGenerator(root)
    root.mainloop()