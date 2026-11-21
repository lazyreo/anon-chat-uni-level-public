---
description: Kurigram / Pyrogram Markdown text formatting (default)
globs:
  - "**/*.py"
---

# Text formatting (Markdown, default)

Source summary of [Kurigram Text Formatting](https://docs.kurigram.icu/topics/text-formatting/).

Use **Markdown only**. Rely on the library default parser — do not pass or mention parse mode on send/edit/reply calls. Do not use HTML tags.

Shape each message to fit the content. No fixed template (emoji/title/body helpers are optional, not required).

## Markdown syntax

```text
**bold**
__italic__
--underline--
~~strike~~
||spoiler||
[label](https://example.com/)
[label](tg://user?id=123456789)
`inline code`
![🔥](12345678901234567890)          # custom emoji by id
```
pre / code block
```
> Quoted / highlighted text
```

Styles can nest, e.g. `**bold, --underline--**` or `**bold __italic --underline ~~strike~~--__**`.

## Highlighting

To call out important lines, warnings, tips, or key values, use a **block quote** (`>`), not bold spam or a rigid title layout:

```python
text = (
    "Payment received.\n\n"
    "> Order #1842 is confirmed and queued for shipping."
)

await message.reply_text(text)
```

## Other examples

```python
await app.send_message(
    "me",
    (
        "**bold**, "
        "__italic__, "
        "--underline--, "
        "~~strike~~, "
        "||spoiler||, "
        "[URL](https://pyrogram.org), "
        "`code`"
    ),
)
```

```python
text = (
    "Order created.\n\n"
    "Track it with id `ORD-1842`, or open [status](https://example.com/o/1842)."
)

await message.reply_text(text)
```

## Guidelines

- Pick whatever Markdown fits: bold, italic, code, links, spoilers, block quotes, etc.
- Prefer `>` block quotes when you need to highlight something.
- Do not decorate every word — keep copy short and human.
- Never wrap user-facing strings in HTML. Never set parse mode in call sites.
