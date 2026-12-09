# Book JSON Schema

One JSON file holds a batch of books (5–10 is comfortable; a 100-book list becomes ~10 files). The builder `scripts/build_notes.py` renders it, and refuses any book whose `[Original]` lines are not found in the source text.

```json
{
  "books": [
    {
      "title": "The Great Gatsby",
      "cn": "了不起的盖茨比",
      "stem": "The Great Gatsby-reading-notes-plain",
      "author": "F. Scott Fitzgerald",
      "year": "1925",
      "difficulty": "B",
      "file": "the great gatsby(了不起的盖茨比).txt",
      "text_used": "Project Gutenberg eBook #64317 (1925 text)",
      "quote_head": "Ten Lines Worth Remembering",
      "one_para": ["para 1", "para 2", "para 3"],
      "author_ctx": ["para 1", "para 2", "para 3", "para 4"],
      "chain": [["Beat title.", "One or two sentences of plot logic."]],
      "concepts": [["Term", "Plain-English gloss plus a life example."]],
      "chapters": [["1", "What happens", "Core chapter", "Why it matters"]],
      "quotes": [["verbatim quote", "Ch. 1", "One plain-English gloss."]],
      "right": ["strength 1", "strength 2"],
      "push": ["limit 1", "limit 2"],
      "today": ["para 1", "para 2"],
      "questions": ["q1", "q2", "q3"],
      "howto": ["skim path", "deep path"]
    }
  ]
}
```

A trimmed, working record is in `assets/books-sample.json`.

## Fields

| Field | Type | Target | Notes |
|---|---|---|---|
| `title` | str | — | English title as printed; becomes the H1 |
| `cn` | str | — | Chinese title, shown in the subtitle line |
| `stem` | str | — | Output filename stem; must end `-reading-notes-plain` |
| `author` | str | — | Name (+ dates or pen-name note if useful) |
| `year` | str | — | First publication year |
| `difficulty` | str | `A`/`B`/`C` | A = accessible to a teen, B = needs some patience, C = dense or dated prose |
| `file` | str | — | Exact `.txt` filename in the source folder (see `gutenberg-workflow.md` on non-ASCII names) |
| `text_used` | str | — | One provenance line, e.g. `Project Gutenberg eBook #1661`. The only allowed process note in the output |
| `quote_head` | str | — | Section-6 heading; `Ten Lines Worth Remembering` (standard) or `Fourteen Lines Worth Remembering` (deep) |
| `one_para` | list[str] | 3 paras, 150–250 words total | What the book is, the problem, the answer, what the reader gains |
| `author_ctx` | list[str] | 3–4 paras | Author, writing circumstances, era; flag dated assumptions here, develop them in `push` |
| `chain` | list[[str, str]] | 5–7 beats | Each beat: a short bold label + the causal step. Together they must carry the whole book |
| `concepts` | list[[str, str]] | 6–10 rows | For fiction: names, places, recurring objects/motifs, social types. Gloss + everyday comparison |
| `chapters` | list[[str, str, str, str]] | one row per chapter (or per part for very long books) | `[number, what happens, tag, why it matters]`; tag ∈ `Core chapter` / `Close read` / `Background` — no stars |
| `quotes` | list[[str, str, str]] | 10 (standard) / 12–15 (deep) | `[verbatim text, "Ch. N", gloss]`. The quote must exist in the source after normalization; see the iron rule |
| `right` | list[str] | 3–4 | What the book genuinely does well |
| `push` | list[str] | 3–4 | Blind spots: empire, race, gender, class, science, class assumptions. Say it plainly, without moralising |
| `today` | list[str] | 2–3 paras | Contemporary phenomenon + a literary cross-check + 1–2 further-reading titles |
| `questions` | list[str] | 3 | Open, personal, unanswerable by lookup |
| `howto` | list[str] | 3–4 | Skim path, deep path, one re-read suggestion |

## Writing rules that the builder cannot enforce

- **Quote fidelity is checked mechanically; paraphrase is not.** The normalizer strips markup, dashes, quotes, punctuation, and case. If a quote passes, it is still possible that you joined two sentences with a period — read each one against the source once by eye.
- **Do not put a quote in `chain` or `today` in quotation marks** unless it is verified; paraphrase there instead.
- **Keep the causal chain causal.** "Then this happens" is a summary; "because X, Y becomes possible, so Z fails" is a chain.
- **Chapter rows must follow the book's own order.** Skipping dull chapters is what the `Background` tag is for.
- **Section 7 is where historical honesty lives.** A Victorian adventure novel that treats Africa as a treasure chest should be named as such — and still judged as a piece of craft.
