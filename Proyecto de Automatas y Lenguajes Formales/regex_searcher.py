import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox, simpledialog
import re
import requests
from datetime import datetime

class RegexSearcher:
    def __init__(self, root):
        self.root = root
        self.root.title("Buscador con Expresiones Regulares - Proyecto Automatas")
        self.root.geometry("1100x800")
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Frame principal con notebook (pestañas)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña 1: Buscador
        self.search_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.search_tab, text="Buscador")
        
        # Pestaña 2: Tutorial
        self.tutorial_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tutorial_tab, text="Tutorial y Ejemplos")
        
        self.setup_search_tab()
        self.setup_tutorial_tab()
    
    def setup_search_tab(self):
        """Configurar pestaña de búsqueda"""
        # Configurar grid
        self.search_tab.columnconfigure(0, weight=1)
        self.search_tab.rowconfigure(3, weight=1)
        self.search_tab.rowconfigure(5, weight=1)
        
        # SECCION 1: TITULO
        title_frame = ttk.Frame(self.search_tab)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(title_frame, text="Buscador con Expresiones Regulares", 
                 font=('Arial', 18, 'bold'), foreground='#2c3e50').pack()
        ttk.Label(title_frame, text="Busca patrones en texto usando RegEx", 
                 font=('Arial', 10), foreground='#7f8c8d').pack()
        
        # SECCION 2: CARGA DE TEXTO
        load_frame = ttk.LabelFrame(self.search_tab, text="PASO 1: Cargar o Escribir Texto", 
                                    padding="15")
        load_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        load_frame.columnconfigure(0, weight=1)
        
        # Botones de carga
        btn_frame = ttk.Frame(load_frame)
        btn_frame.grid(row=0, column=0, pady=(0, 10))
        
        ttk.Button(btn_frame, text="Abrir Archivo de Texto", 
                  command=self.load_file, width=25).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cargar desde URL", 
                  command=self.load_url, width=25).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Limpiar Todo", 
                  command=self.clear_text, width=20).pack(side=tk.LEFT, padx=5)
        
        # Área de texto
        ttk.Label(load_frame, text="Texto donde buscar (puedes escribir o pegar aqui):", 
                 font=('Arial', 9, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=(5, 2))
        
        self.text_input = scrolledtext.ScrolledText(load_frame, height=12, width=100,
                                                    wrap=tk.WORD, font=('Consolas', 10),
                                                    relief=tk.SOLID, borderwidth=1)
        self.text_input.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Configurar tags para resaltar en el texto de entrada
        self.text_input.tag_configure("match_highlight", background="#ffeb3b", foreground="black")
        
        # Texto de ejemplo por defecto
        ejemplo_texto = """Juan Perez
Email: juan.perez@gmail.com
Telefono: 2345-6789 o 54321234
Direccion: Calle 12-34, Zona 10, Guatemala
NIT: 12345678-9
Fecha de nacimiento: 15/05/1990
Sitio web: https://www.ejemplo.com.gt
IP del servidor: 192.168.1.100
Carnet: 201234567
Otro email: maria.lopez@universidad.edu.gt
Telefono oficina: 2222-3333"""
        
        self.text_input.insert(1.0, ejemplo_texto)
        
        # SECCION 3: EXPRESION REGULAR
        regex_frame = ttk.LabelFrame(self.search_tab, text="PASO 2: Elegir Patron a Buscar", 
                                     padding="15")
        regex_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        regex_frame.columnconfigure(0, weight=1)
        
        # Botones de patrones rápidos
        ttk.Label(regex_frame, text="Patrones Comunes (clic para usar):", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        quick_frame = ttk.Frame(regex_frame)
        quick_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        patterns = [
            ("Emails", r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
             "Busca correos electronicos"),
            ("Telefonos", r'\b\d{4}-\d{4}\b|\b\d{8}\b', 
             "Busca numeros telefonicos"),
            ("URLs", r'https?://[^\s]+', 
             "Busca paginas web"),
            ("Fechas", r'\b\d{1,2}/\d{1,2}/\d{2,4}\b', 
             "Busca fechas (dd/mm/yyyy)"),
            ("NITs", r'\b\d{7,8}-\d\b', 
             "Busca numeros de NIT"),
            ("IPs", r'\b(?:\d{1,3}\.){3}\d{1,3}\b', 
             "Busca direcciones IP"),
            ("Solo Numeros", r'\b\d+\b', 
             "Busca cualquier numero")
        ]
        
        for i, (name, pattern, desc) in enumerate(patterns):
            btn = ttk.Button(quick_frame, text=name, 
                           command=lambda p=pattern, d=desc: self.set_pattern(p, d),
                           width=18)
            btn.grid(row=i//4, column=i%4, padx=3, pady=3)
        
        # Campo de expresión regular
        pattern_frame = ttk.Frame(regex_frame)
        pattern_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 5))
        pattern_frame.columnconfigure(1, weight=1)
        
        ttk.Label(pattern_frame, text="Expresion Regular:", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5)
        
        self.regex_entry = ttk.Entry(pattern_frame, font=('Consolas', 12))
        self.regex_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        # Etiqueta de descripción
        self.pattern_desc = ttk.Label(regex_frame, text="Selecciona un patron de arriba o escribe tu propia expresion regular", 
                                     font=('Arial', 9), foreground='#3498db')
        self.pattern_desc.grid(row=3, column=0, sticky=tk.W, pady=5)
        
        # Opciones
        options_frame = ttk.Frame(regex_frame)
        options_frame.grid(row=4, column=0, pady=5)
        
        self.case_sensitive = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Distinguir Mayusculas/Minusculas (Case Sensitive)", 
                       variable=self.case_sensitive).pack(side=tk.LEFT, padx=10)
        
        # BOTON DE BUSQUEDA GRANDE
        search_btn_frame = ttk.Frame(self.search_tab)
        search_btn_frame.grid(row=4, column=0, pady=15)
        
        self.search_btn = tk.Button(search_btn_frame, text="BUSCAR COINCIDENCIAS", 
                                    command=self.search_pattern,
                                    font=('Arial', 14, 'bold'),
                                    bg='#27ae60', fg='white',
                                    padx=30, pady=15,
                                    cursor='hand2',
                                    relief=tk.RAISED,
                                    borderwidth=3)
        self.search_btn.pack()
        
        # SECCION 4: RESULTADOS
        results_frame = ttk.LabelFrame(self.search_tab, text="RESULTADOS", padding="15")
        results_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)
        
        # Contador de resultados
        self.result_label = ttk.Label(results_frame, text="Coincidencias encontradas: 0", 
                                     font=('Arial', 12, 'bold'), foreground='#e74c3c')
        self.result_label.grid(row=0, column=0, pady=(0, 10))
        
        # Área de resultados
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, width=100,
                                                      wrap=tk.WORD, font=('Consolas', 10),
                                                      relief=tk.SOLID, borderwidth=1)
        self.results_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Botón exportar
        ttk.Button(results_frame, text="Exportar Resultados a Archivo", 
                  command=self.export_results).grid(row=2, column=0, pady=(10, 0))
        
        # Configurar tags para colores
        self.results_text.tag_configure("highlight", background="#ffeb3b", foreground="black", 
                                       font=('Consolas', 10, 'bold'))
        self.results_text.tag_configure("line_number", foreground="#2196f3", 
                                       font=('Consolas', 10, 'bold'))
        self.results_text.tag_configure("normal", foreground="#424242")
    
    def setup_tutorial_tab(self):
        """Configurar pestaña de tutorial"""
        self.tutorial_tab.columnconfigure(0, weight=1)
        self.tutorial_tab.rowconfigure(0, weight=1)
        
        tutorial_text = scrolledtext.ScrolledText(self.tutorial_tab, wrap=tk.WORD, 
                                                 font=('Arial', 10), padx=20, pady=20)
        tutorial_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        tutorial_content = """
===============================================================================
                     TUTORIAL: EXPRESIONES REGULARES                       
===============================================================================

QUE SON LAS EXPRESIONES REGULARES?
--------------------------------------
Las expresiones regulares (RegEx) son patrones que se utilizan para buscar
texto de forma inteligente. Son como una "busqueda avanzada" que te permite
encontrar informacion especifica dentro de textos grandes.


EJEMPLOS PRACTICOS CON EL TEXTO DE PRUEBA
-----------------------------------------------

1. BUSCAR EMAILS
   Patron: \\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}\\b
   Encuentra: juan.perez@gmail.com, maria.lopez@universidad.edu.gt
   
2. BUSCAR TELEFONOS
   Patron: \\d{4}-\\d{4}
   Encuentra: 2345-6789, 2222-3333
   
3. BUSCAR NUMEROS DE 8 DIGITOS
   Patron: \\b\\d{8}\\b
   Encuentra: 54321234, 12345678
   
4. BUSCAR NITs
   Patron: \\d{7,8}-\\d
   Encuentra: 12345678-9
   
5. BUSCAR FECHAS
   Patron: \\d{1,2}/\\d{1,2}/\\d{4}
   Encuentra: 15/05/1990
   
6. BUSCAR URLs
   Patron: https?://[^\\s]+
   Encuentra: https://www.ejemplo.com.gt
   
7. BUSCAR DIRECCIONES IP
   Patron: \\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b
   Encuentra: 192.168.1.100
   
8. BUSCAR CARNETS (9 DIGITOS)
   Patron: \\b\\d{9}\\b
   Encuentra: 201234567


SIMBOLOS BASICOS DE REGEX
---------------------------
\\d    = Cualquier digito (0-9)
\\w    = Cualquier letra o numero
\\s    = Espacio en blanco
.     = Cualquier caracter
*     = Cero o mas veces
+     = Una o mas veces
?     = Cero o una vez
{n}   = Exactamente n veces
{n,m} = Entre n y m veces
[abc] = Cualquiera de: a, b o c
[0-9] = Cualquier digito del 0 al 9
^     = Inicio de linea
$     = Final de linea
\\b    = Limite de palabra


CONSEJOS PARA USAR EL PROGRAMA
--------------------------------
- Puedes escribir directamente en el area de texto
- O cargar archivos .txt con el boton "Abrir Archivo"
- Usa los botones de patrones comunes para empezar rapido
- Las coincidencias aparecen resaltadas en AMARILLO en el texto original
- El numero de linea aparece en AZUL en los resultados
- Puedes exportar los resultados a un archivo de texto


EJEMPLOS PERSONALIZADOS
-------------------------
• Buscar palabras que empiecen con "G":
  \\bG\\w+
  
• Buscar numeros entre 100 y 999:
  \\b[1-9]\\d{2}\\b
  
• Buscar palabras de exactamente 5 letras:
  \\b\\w{5}\\b
  
• Buscar lineas que contengan "correo" o "email":
  (correo|email)


RECURSOS ADICIONALES
----------------------
• regex101.com - Probador de RegEx en linea
• regexr.com - Otra herramienta interactiva
• Wikipedia: Expresion Regular


===============================================================================
                 Ahora ve a la pestana "Buscador" y prueba!
===============================================================================
"""
        
        tutorial_text.insert(1.0, tutorial_content)
        tutorial_text.config(state='disabled')
    
    def set_pattern(self, pattern, description):
        """Establecer patrón seleccionado"""
        self.regex_entry.delete(0, tk.END)
        self.regex_entry.insert(0, pattern)
        self.pattern_desc.config(text=description)
    
    def load_file(self):
        """Cargar archivo de texto"""
        filename = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_input.delete(1.0, tk.END)
                    self.text_input.insert(1.0, content)
                messagebox.showinfo("Exito", f"Archivo cargado correctamente:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar el archivo:\n{str(e)}")
    
    def load_url(self):
        """Cargar contenido desde URL"""
        url = simpledialog.askstring("Cargar desde URL", 
                                    "Ingrese la URL completa:\n(ejemplo: https://ejemplo.com)")
        if url:
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                self.text_input.delete(1.0, tk.END)
                self.text_input.insert(1.0, response.text)
                messagebox.showinfo("Exito", f"Contenido cargado desde:\n{url}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar la URL:\n{str(e)}")
    
    def clear_text(self):
        """Limpiar todo"""
        # Remover resaltados del texto de entrada
        self.text_input.tag_remove("match_highlight", "1.0", tk.END)
        
        self.text_input.delete(1.0, tk.END)
        self.results_text.delete(1.0, tk.END)
        self.regex_entry.delete(0, tk.END)
        self.result_label.config(text="Coincidencias encontradas: 0")
        self.pattern_desc.config(text="Selecciona un patron de arriba o escribe tu propia expresion regular")
    
    def search_pattern(self):
        """Buscar patrón en el texto"""
        pattern = self.regex_entry.get()
        text = self.text_input.get(1.0, tk.END)
        
        if not pattern:
            messagebox.showwarning("Advertencia", 
                                 "Por favor ingrese una expresion regular\n\n" + 
                                 "Puedes usar los botones de patrones comunes\n" +
                                 "o escribir tu propia expresion.")
            return
        
        if not text.strip():
            messagebox.showwarning("Advertencia", 
                                 "Por favor ingrese o cargue un texto para buscar")
            return
        
        try:
            # Configurar flags
            flags = re.MULTILINE
            if self.case_sensitive.get():
                # Si está marcado, NO usar IGNORECASE (sí distinguir mayúsculas)
                pass
            else:
                # Si NO está marcado, usar IGNORECASE (no distinguir mayúsculas)
                flags |= re.IGNORECASE
            
            # Buscar coincidencias
            regex = re.compile(pattern, flags)
            
            # Limpiar resaltados previos en el texto de entrada
            self.text_input.tag_remove("match_highlight", "1.0", tk.END)
            
            # Limpiar resultados anteriores
            self.results_text.delete(1.0, tk.END)
            
            # Procesar línea por línea
            lines = text.split('\n')
            matches_count = 0
            lines_with_matches = 0
            
            # Para resaltar en el texto original
            current_pos = "1.0"
            
            for line_num, line in enumerate(lines, 1):
                matches = list(regex.finditer(line))
                if matches:
                    lines_with_matches += 1
                    
                    # Resaltar en el texto de entrada ORIGINAL
                    for match in matches:
                        # Calcular posición en el texto de entrada
                        start_idx = f"{line_num}.{match.start()}"
                        end_idx = f"{line_num}.{match.end()}"
                        self.text_input.tag_add("match_highlight", start_idx, end_idx)
                        matches_count += 1
                    
                    # Mostrar en resultados
                    self.results_text.insert(tk.END, f"Linea {line_num}: ", "line_number")
                    
                    # Construir línea con resaltado
                    last_end = 0
                    for match in matches:
                        # Texto antes del match
                        self.results_text.insert(tk.END, line[last_end:match.start()], "normal")
                        # Match resaltado
                        self.results_text.insert(tk.END, match.group(), "highlight")
                        last_end = match.end()
                    
                    # Texto después del último match
                    self.results_text.insert(tk.END, line[last_end:] + "\n", "normal")
            
            # Actualizar contador
            if matches_count > 0:
                self.result_label.config(
                    text=f"Coincidencias encontradas: {matches_count} en {lines_with_matches} linea(s)",
                    foreground='#27ae60'
                )
                messagebox.showinfo("Busqueda Completa", 
                                  f"Se encontraron {matches_count} coincidencias\n" +
                                  f"en {lines_with_matches} linea(s) del texto.\n\n" +
                                  "Las coincidencias estan resaltadas en AMARILLO\n" +
                                  "tanto en el texto original como en los resultados.")
            else:
                self.results_text.insert(tk.END, "No se encontraron coincidencias.\n\n", "line_number")
                self.results_text.insert(tk.END, "Sugerencias:\n", "normal")
                self.results_text.insert(tk.END, "- Verifica que la expresion regular sea correcta\n", "normal")
                self.results_text.insert(tk.END, "- Prueba con otro patron de los botones de arriba\n", "normal")
                self.results_text.insert(tk.END, "- Desactiva 'Case Sensitive' si buscas sin importar mayusculas\n", "normal")
                
                self.result_label.config(
                    text="No se encontraron coincidencias",
                    foreground='#e74c3c'
                )
                messagebox.showinfo("Sin Resultados", 
                                  "No se encontraron coincidencias con el patron especificado.\n\n" +
                                  "Prueba con otro patron o verifica tu expresion regular.")
            
        except re.error as e:
            messagebox.showerror("Error de RegEx", 
                               f"La expresion regular es invalida:\n\n{str(e)}\n\n" +
                               "Verifica la sintaxis o usa uno de los patrones predefinidos.")
        except Exception as e:
            messagebox.showerror("Error", f"Error durante la busqueda:\n{str(e)}")
    
    def export_results(self):
        """Exportar resultados a archivo"""
        results = self.results_text.get(1.0, tk.END)
        if not results.strip() or "No se encontraron coincidencias" in results:
            messagebox.showwarning("Advertencia", "No hay resultados para exportar")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivo de texto", "*.txt"), ("Todos los archivos", "*.*")],
            initialfile=f"resultados_busqueda_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write("=" * 80 + "\n")
                    file.write("RESULTADOS DE BUSQUEDA CON EXPRESIONES REGULARES\n")
                    file.write("=" * 80 + "\n\n")
                    file.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    file.write(f"Patron RegEx: {self.regex_entry.get()}\n")
                    file.write(f"Total de coincidencias: {self.result_label.cget('text')}\n")
                    file.write("\n" + "-" * 80 + "\n\n")
                    file.write(results)
                    file.write("\n" + "=" * 80 + "\n")
                messagebox.showinfo("Exito", f"Resultados exportados correctamente a:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = RegexSearcher(root)
    root.mainloop()