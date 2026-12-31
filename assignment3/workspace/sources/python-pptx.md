# python-pptx: Presentations

Source id: `python-pptx`
Use for the slides about how this deck was made.
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- python-pptx creates and changes PowerPoint files from Python code.
- `Presentation()` starts from a default template with no slides; `Presentation("file.pptx")` opens an existing file.
- `.save("name.pptx")` writes the file.
- In this project one `Presentation` is created for each build, saved once, then opened again and checked.

## Limits and responsibilities

- It writes the file but does not display it, so it does not report text that overflows. This project estimates that itself.
- The PDF is made separately, by LibreOffice.
