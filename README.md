<div align="center">

# 📄 PDF Toolkit by Cyberdemon19

**Version 1.0**

A powerful local PDF toolkit for Windows with a modern dark UI.  
Una poderosa herramienta PDF local para Windows con una interfaz oscura moderna.

[![Release](https://img.shields.io/badge/Download-v1.0-blue?style=for-the-badge&logo=windows)](../../releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow?style=for-the-badge&logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

![PDF Toolkit Screenshot](screenshot.png)

</div>

---

## 🇺🇸 English

### What is PDF Toolkit?

PDF Toolkit is a free, open-source desktop application for Windows that lets you work with PDF files entirely offline — no internet required, no data sent to any server. It replicates the most useful features of online tools like iLovePDF, but runs locally on your machine.

### ✨ Features

**Organize PDF**
- 🗂 **Merge PDF** — Combine multiple PDFs into one
- ✂ **Split PDF** — Split by page ranges or every N pages
- ✕ **Remove Pages** — Delete specific pages
- ↑ **Extract Pages** — Save selected pages as a new PDF
- ⇅ **Reorder Pages** — Drag pages up/down to reorder
- 📷 **Scan to PDF** — Capture from webcam and save as PDF

**Optimize PDF**
- ◈ **Compress PDF** — Reduce file size using Ghostscript (same results as iLovePDF — up to 95% reduction)
- ⚙ **Repair PDF** — Fix corrupted PDF files
- ◎ **OCR PDF** — Make scanned PDFs searchable (text selection, Ctrl+F)

**Convert to PDF**
- 🖼 **JPG to PDF** — One or multiple images to PDF
- 📝 **Word to PDF** — .docx to PDF via Microsoft Word
- 📊 **PowerPoint to PDF** — .pptx to PDF via PowerPoint
- 📋 **Excel to PDF** — .xlsx to PDF via Excel

**Convert from PDF**
- 🖼 **PDF to JPG** — Export each page as an image
- 📝 **PDF to Word** — Convert to editable .docx
- 📊 **PDF to PowerPoint** — Convert pages to slides
- 📋 **PDF to Excel** — Extract tables to .xlsx
- 🗄 **PDF to PDF/A** — Convert to archival format

**Edit PDF**
- ↻ **Rotate PDF** — Rotate pages 90°/180°/270°
- \# **Insert Page Numbers** — Add page numbers with position and font options
- ◌ **Add Watermark** — Text watermark with opacity and position control
- ⊡ **Crop PDF** — Remove page margins
- ✎ **Annotate PDF** — Add text annotations
- ≡ **PDF Forms** — Fill existing PDF form fields

### 🚀 Installation

**No Python required. Just download and run.**

1. Go to the [**Releases**](../../releases/latest) page
2. Download `PDF_Toolkit.exe`
3. Double-click to run — no installation needed

> On first launch, Windows may show a SmartScreen warning. Click **"More info" → "Run anyway"**. This happens because the app is not code-signed.

### ⚙️ Automatic dependencies

The app handles external tools automatically — no manual setup needed:

| Tool | Used for | How it's handled |
|------|----------|-----------------|
| Ghostscript | Compress PDF, PDF/A | Auto-downloaded and installed when needed |
| Tesseract OCR | OCR PDF | Auto-downloaded and installed when needed |
| Microsoft Office | Word/Excel/PPT → PDF | Uses your existing Office installation via pywin32 |

### 🌐 Languages
Switch between **English** and **Spanish** from the top bar. The choice is saved automatically.

### 📁 Output files
Processed files are saved to `~/PDF_Toolkit_Output/` by default. You can change this from the top bar at any time.

---

## 🇪🇸 Español

### ¿Qué es PDF Toolkit?

PDF Toolkit es una aplicación de escritorio gratuita y de código abierto para Windows que te permite trabajar con archivos PDF completamente sin conexión — no requiere internet ni envía datos a ningún servidor. Replica las funciones más útiles de herramientas en línea como iLovePDF, pero funciona localmente en tu equipo.

### ✨ Funciones

**Organizar PDF**
- 🗂 **Unir PDF** — Combinar varios PDFs en uno
- ✂ **Dividir PDF** — Dividir por rango de páginas o cada N páginas
- ✕ **Eliminar páginas** — Borrar páginas específicas
- ↑ **Extraer páginas** — Guardar páginas seleccionadas como nuevo PDF
- ⇅ **Ordenar páginas** — Mover páginas arriba/abajo para reordenarlas
- 📷 **Escanear a PDF** — Capturar desde webcam y guardar como PDF

**Optimizar PDF**
- ◈ **Comprimir PDF** — Reducir tamaño usando Ghostscript (mismos resultados que iLovePDF — hasta 95% de reducción)
- ⚙ **Reparar PDF** — Reparar archivos PDF corruptos
- ◎ **OCR PDF** — Hacer PDFs escaneados buscables (selección de texto, Ctrl+F)

**Convertir a PDF**
- 🖼 **JPG a PDF** — Una o varias imágenes a PDF
- 📝 **Word a PDF** — .docx a PDF usando Microsoft Word
- 📊 **PowerPoint a PDF** — .pptx a PDF usando PowerPoint
- 📋 **Excel a PDF** — .xlsx a PDF usando Excel

**Convertir desde PDF**
- 🖼 **PDF a JPG** — Exportar cada página como imagen
- 📝 **PDF a Word** — Convertir a .docx editable
- 📊 **PDF a PowerPoint** — Convertir páginas a diapositivas
- 📋 **PDF a Excel** — Extraer tablas a .xlsx
- 🗄 **PDF a PDF/A** — Convertir a formato de archivo

**Editar PDF**
- ↻ **Rotar PDF** — Rotar páginas 90°/180°/270°
- \# **Insertar números de página** — Añadir números con opciones de posición y fuente
- ◌ **Marca de agua** — Marca de agua de texto con control de opacidad y posición
- ⊡ **Recortar PDF** — Eliminar márgenes de página
- ✎ **Anotar PDF** — Añadir anotaciones de texto
- ≡ **Formularios PDF** — Rellenar campos de formularios PDF

### 🚀 Instalación

**No necesitas Python. Solo descarga y ejecuta.**

1. Ve a la página de [**Releases**](../../releases/latest)
2. Descarga `PDF_Toolkit.exe`
3. Doble clic para ejecutar — no requiere instalación

> Al primer uso, Windows puede mostrar una advertencia de SmartScreen. Haz clic en **"Más información" → "Ejecutar de todas formas"**. Esto ocurre porque la app no tiene firma de código.

### ⚙️ Dependencias automáticas

La app gestiona las herramientas externas automáticamente — no necesitas configurar nada manualmente:

| Herramienta | Usada para | Cómo se gestiona |
|-------------|-----------|-----------------|
| Ghostscript | Comprimir PDF, PDF/A | Se descarga e instala automáticamente cuando se necesita |
| Tesseract OCR | OCR PDF | Se descarga e instala automáticamente cuando se necesita |
| Microsoft Office | Word/Excel/PPT → PDF | Usa tu instalación de Office existente via pywin32 |

### 🌐 Idiomas
Cambia entre **inglés** y **español** desde la barra superior. La selección se guarda automáticamente.

### 📁 Archivos de salida
Los archivos procesados se guardan en `~/PDF_Toolkit_Output/` por defecto. Puedes cambiarlo desde la barra superior en cualquier momento.

---

## 🛠️ Build from source

```bash
git clone https://github.com/Cyberdemon19/pdf-toolkit
cd pdf-toolkit
pip install -r requirements.txt
python main.py
```

To build the `.exe`:
```bash
python build.py
```

---

<div align="center">

Made with ❤️ by **Cyberdemon19**

</div>
