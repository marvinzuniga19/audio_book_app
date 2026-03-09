# file_handler.py
import os
import tkinter.filedialog as filedialog
import PyPDF2

def open_file_dialog():
    """Abre diálogo para seleccionar archivos .txt o .pdf."""
    return filedialog.askopenfilename(filetypes=[
        ("Archivos de texto", "*.txt"),
        ("Documentos PDF", "*.pdf"),
        ("Todos los archivos", "*.*")
    ])

def load_txt(file_path):
    """Lee un archivo .txt y devuelve lista de líneas."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.readlines()

def load_pdf(file_path):
    """Extrae texto de un PDF y devuelve lista de líneas."""
    lines = []
    try:
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            if reader.is_encrypted:
                try:
                    reader.decrypt('')
                except:
                    raise Exception("El PDF está encriptado y no se pudo descifrar.")
            
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    for line in text.splitlines():
                        stripped = line.strip()
                        if stripped:
                            lines.append(stripped + "\n")
    except Exception as e:
        raise Exception(f"Error al leer PDF: {e}")
    return lines

def load_file(file_path):
    """Detecta la extensión del archivo y carga su contenido."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.txt':
        return load_txt(file_path)
    elif ext == '.pdf':
        return load_pdf(file_path)
    else:
        raise ValueError(f"Formato no soportado: {ext}")