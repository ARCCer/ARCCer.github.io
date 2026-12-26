# Chuan (River) Zhu · Academic website

The [academic website](https://chuanzhu.site/) uses Quarto and GitHub Pages.

## Structure

- `cv/` contains the public CV and its LaTeX source.
- Root `.qmd` files and `_includes/`: the five website pages and shared public paper entries.
- `checks/check_site.py` verifies the files, links, downloads and metadata in the Pages artifact.

## Workflow

1. Update the relevant pages and shared entries using verified public information.
2. When the CV changes, rebuild the public edition and check its date, contents and embedded links.
3. Render and validate the site. Check both the Git file list and the rendered output before publication.

## Local website review

From the repository root, run these commands. The public CV build requires TeX Live only when the PDF changes. The site build uses the checked-in PDF.

```sh
cd cv
pdflatex -halt-on-error -jobname=Chuan_CV public.tex
pdflatex -halt-on-error -jobname=Chuan_CV public.tex
cd ..
quarto render
python checks/check_site.py
python -m http.server 4287 --bind 127.0.0.1 --directory _site
```

Open [the local preview](http://127.0.0.1:4287/). Serve only `_site/`. Check the two downloads, search, keyboard navigation and phone layout. Review the exact staged files before any push to `main`, which triggers publication. The repository itself is public. Ignoring files or excluding them from Quarto does not remove existing tracked files.
