# Read Paper Bilingually

Read a paper in your chosen language with the original in view. Each PDF spread pairs one source page with its translation. The offline HTML reader keeps corresponding paragraphs together as you scroll.

[Illustrated guide](docs/Paper_Reading_Guide.pdf) · [English–Chinese PDF](docs/sample.en-zh.pdf) · [Offline HTML](docs/sample.en-zh.html) · [Skill instructions](read-paper-bilingually/SKILL.md)

## Try it with one page

Upload [the English sample](docs/source-en.pdf), select the skill and use this prompt.

> Translate this page into Simplified Chinese. Keep the English original on the left and the translation on the right. Preserve the graph, equation numbers and figure captions. Give me a bilingual PDF.

![A PDF spread shows the English description of a two-level system on the left and its Simplified Chinese translation on the right. Equation (1) and the graph line up across the spread.](docs/pdf-preview.png)

Follow the orange dot in Figure 1. Both curves reach their minimum at θ = 0. The English and Chinese captions describe the same point, and the equation above each plot keeps its original number.

## Get started

1. Download this repository and extract it. Import the **[read-paper-bilingually](read-paper-bilingually/)** folder into a client that supports custom skills. Keep the scripts and assets inside the folder. If your client expects a ZIP, compress just that folder.
2. Select the skill or invoke `$read-paper-bilingually` in clients that support this syntax. Attach a PDF or DOCX, or paste the text.
3. Name your target language and choose PDF, offline HTML or both. PDF is the default. If you have already chosen a language for the current task, the skill can reuse it. Otherwise, it asks before translating.

Choose the language when you request the translation. To change it later, ask for a new copy in another language.

| What you want | What to ask |
| --- | --- |
| A short preview | Translate pages 1–3 into Simplified Chinese. |
| A regional variety | Use Traditional Chinese as written in Taiwan. Keep English technical terms in parentheses. |
| Notes in a different language | Translate the paper into French. Explain the assumptions of each theorem in English. |
| Two translations | Make separate Japanese and German PDFs, each paired with the original. |
| Both formats | Translate into Brazilian Portuguese (pt-BR) and give me both PDF and HTML. |

## Read by paragraph

Download the [HTML example](docs/sample.en-zh.html) and open it in a browser. The graph is embedded, so you can read it offline. The labels stay visible as you scroll, and each new pair starts on the same line even when one language takes more space.

![An offline reader pairs each English paragraph with its Simplified Chinese translation. The two language labels stay above their columns.](docs/html-preview.png)

Choose **PDF** to annotate a page or cite a figure by page number. Choose **HTML** to resize the text and compare individual passages. For other language pairs, see the [Japanese PDF](docs/sample.en-ja.pdf) and [Arabic HTML reader](docs/sample.en-ar.html).

## Reproduce the examples

The model translates the paper. The scripts below lay out material that has already been translated. Both examples include their translations, so you can rebuild them locally without a translation service or an API key.

Run the commands from the repository root with Python 3.10 or later.

### PDF

The [original](docs/source-en.pdf) and [translated page](docs/target-zh.pdf) have the same dimensions. For longer papers, the two inputs must also have the same page count. The output preserves the appearance of existing annotations. Keep the original if you need to edit them later.

```bash
python -m pip install "PyMuPDF>=1.26.6"
python read-paper-bilingually/scripts/pair_pages.py docs/source-en.pdf docs/target-zh.pdf output.en-zh.pdf
```

### Offline HTML

The reader uses the Python standard library. Each row in [the example data](docs/pairs.en-zh.json) holds a pair of passages, a formula or a figure with two captions. Keep [the graph](docs/energy-curve.png) beside the JSON file until you generate the reader. The finished HTML file works on its own.

```bash
python read-paper-bilingually/scripts/build_reader.py docs/pairs.en-zh.json output.en-zh.html
```

## Reading tips

- Try one dense page first. Check terminology, minus signs and subscripts against the original, especially in scanned material.
- If your browser shows empty squares, install a font for the target language or use the PDF with embedded fonts.
- Before uploading unpublished research, check that your chosen model environment meets your confidentiality requirements. The two layout scripts run locally.
