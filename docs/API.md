# Local service API

The service listens on `127.0.0.1:26610` by default. It accepts and returns
UTF-8 plain text. It never contacts a remote server.

## GET /health

Returns `ok` with HTTP 200 when the service is running.

## POST /translate

Query parameters:

| Name | Values | Default | Meaning |
|---|---|---|---|
| `src` | `AUTO`, `CHS`, `CHT`, `CHYUE`, `ENG`, `JPN`, `KOR`, `FRA`, `DEU`, `RUS`, `ESN`, `PTG`, `ITA`, `TH`, `TRK`, `PLK` | `AUTO` | Source language |
| `dst` | same list, without `AUTO` | `CHS` | Target language |

Request body: the text to translate, UTF-8, `Content-Type: text/plain; charset=utf-8`.

Response: the translated text, UTF-8, HTTP 200. On failure the service returns
HTTP 500 and a short error message.

Example:

```text
POST /translate?src=ENG&dst=CHS
Content-Type: text/plain; charset=utf-8

The weather will improve tomorrow.
```

## Long text

Text longer than `chunk_tokens` (default 700 estimated tokens) is split at line
and sentence boundaries, translated chunk by chunk, and joined with newlines.
This keeps every request inside the model context and avoids context-overflow
errors. The chunk size is set in `config.json`.

## Glossary

If `glossary.txt` exists next to `config.json`, lines in the form
`source<TAB>target` are used as hints. An entry is only sent when its source
text appears in the chunk being translated. The file is re-read when its
modification time changes.

## Language codes

`AUTO` is accepted for `src` only. The service maps the remaining codes to
language names for the prompt; unknown targets fall back to Chinese for
Chinese-target requests and English otherwise.
