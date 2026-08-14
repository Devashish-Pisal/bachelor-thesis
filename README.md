# Bachelor Thesis

This repository contains the LaTeX source files, figures, bibliography, and supporting material for my bachelor thesis.

---

## Project Structure

```text
bachelor-thesis/
│
├── main.tex                 # Main LaTeX document
├── references.bib           # Bibliography database
├── chapters/                # Thesis chapters
├── frontmatter/             # Title page, abstract, declarations
├── backmatter/              # Appendices and additional sections          
└── images/                  # Images and plots
```

---

## Building the Thesis

The thesis can be compiled using **LaTeX**. The recommended method is using `latexmk`, which automatically runs LaTeX, BibTeX, glossary generation, and multiple compilation passes until all references are resolved.

### Requirements

- Visual Studio Code
- LaTeX Workshop extension (James Yu)
- LaTeX distribution:
  - **MiKTeX** (Windows)
  - **TeX Live** (Linux/macOS) (use command ´sudo apt install texlive-full´ to donwload the full package (10-15 GB), gives better experience)
- `latexmk`
- BibTeX
- `makeglossaries`

> **Note**
>
> On Windows, MiKTeX may require **Strawberry Perl** for `latexmk` to work correctly.
>
> Download: https://strawberryperl.com/

---

## Build Command

```bash
latexmk main.tex
```


---

## Development Environment

Recommended setup:

- Visual Studio Code
- LaTeX Workshop extension
- LTeX+ extension (grammar and style checking)

---

## Version Control

This repository uses **Git** for version control during thesis development.

Generated LaTeX auxiliary files are excluded using `.gitignore`.

---

# Useful Commands

| Command | Description |
|----------|-------------|
| `latexmk main.tex` | Recommended way to compile the thesis. Automatically runs LaTeX, BibTeX, glossaries, and recompiles until all references are resolved. |
| `latexmk -pdf main.tex` | Explicitly builds the PDF using the PDF engine. |
| `latexmk -c main.tex` | Removes auxiliary files (`.aux`, `.log`, `.toc`, etc.) while keeping the generated PDF. |
| `latexmk -C main.tex` | Cleans all generated files, including the PDF. Useful for a completely fresh rebuild. |
| `pdflatex main.tex` | Direct LaTeX compilation. Usually unnecessary when using `latexmk`. |
| `bibtex main` | Generates the bibliography from `references.bib` using `main.aux`. |
| `makeglossaries main` | Generates glossary and acronym files (`.acr`, `.gls`, etc.). |

---

## Typical Compilation Workflow

If compiling manually instead of using `latexmk`:

```bash
pdflatex main.tex
bibtex main
makeglossaries main
pdflatex main.tex
pdflatex main.tex
```

Using `latexmk` is recommended because it automates all of these steps.

---


## License

This work is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0). See the LICENSE file for details.