# ZDSR Local Translate (zdsr-local-translate)

English | [简体中文](README.zh.md)

This is a local offline translation addin for the ZDSR screen reader.

Once installed, when you translate selected text, the clipboard or a buffer with ZDSR's shortcut, the text is processed only by a local model on your own computer, and the translation is read back to you. With a local model, text does not leave your computer, and you do not need to buy an online translation API quota.

---

## Features

- **Local translation**: uses ZDSR's documented translation addin interface (`ITranslationAddin`) and sends text to a lightweight service on `127.0.0.1:26610`.
- **Model-agnostic**: connect to LM Studio or any OpenAI-compatible local service, or let the addin start and stop llama.cpp's `llama-server` on demand so it does not use memory or GPU memory when idle.
- **No extra Python packages**: the background service uses only the Python standard library; there is no pile of third-party packages to `pip install`.
- **Long-text chunking and glossary support**: large blocks of foreign text are split by line and sentence and translated chunk by chunk, which avoids context errors; you can also configure a glossary to keep proper nouns consistent.

---

## Before you start

This is an early open-source project; configuration keys and interfaces may still change. Check that the computer has the following:

- **System and screen reader**: 64-bit Windows 10 or Windows 11, and a licensed ZDSR installation that supports translation addins.
- **Tools**: Python 3 (to run the local translation service), the .NET SDK and the .NET Framework 4.8 Targeting Pack (only needed to build the addin DLL).
- **Translation backend and model (choose one)**:
  - **Option A (LM Studio or another local app)**: download and load a translation model in LM Studio, then enable its local server (default `http://127.0.0.1:1234`).
  - **Option B (llama.cpp managed by the addin)**: download llama.cpp (which includes `llama-server.exe`) and a GGUF translation model. The addin starts it when translation is needed and stops it after an idle period.

### Recommended model

The model we tested with good results is Tencent Hunyuan's open-source **Hy-MT3-1.8B** (Apache-2.0; tested with `Q8_0` quantisation, about 1.91 GB, about 2 GB of GPU memory):

- Hugging Face model page: <https://huggingface.co/tencent/Hy-MT3-1.8B>
- Hugging Face GGUF download: <https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF>
- ModelScope (China): <https://modelscope.cn/models/Tencent-Hunyuan/Hy-MT3-1.8B-GGUF>

You can also use another local model that supports Chat Completions without changing code; just change the model name or model path in the configuration file. See [docs/MODELS.md](docs/MODELS.md) for memory use and recommended settings.

### Tested environment

The following environment was fully tested. Other similar versions usually work but were not tested one by one:

- OS: Windows 11 x64
- ZDSR: 26.7
- Runtime and build: Python 3.14.7, .NET SDK 10.0.401
- Translation backend: llama.cpp b11461 + Hy-MT3-1.8B (Q8_0 quantisation, NVIDIA GPU)

See [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md) for the full dependencies and licences.

---

## Step-by-step installation

> **Note**: fully exit ZDSR before installing. ZDSR locks the addin files while it is running, and the copy will fail if it is still open.

### Step 1: download the code and run the installer

Open PowerShell, enter the project directory and run the installer. If ZDSR is not in the default location, change the path after `-ZdsrDir`:

```powershell
git clone https://github.com/John-Sayer/zdsr-local-translate.git
cd zdsr-local-translate

scripts\install-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

The script builds the addin, installs the background service to `%LOCALAPPDATA%\zdsr-local-translate`, and copies the built addin into ZDSR's directory.

### Step 2: edit the translation configuration

Open the installed configuration file in Notepad. Edit the installed copy below, not the `service\config.example.json` template in the repository:

```text
%LOCALAPPDATA%\zdsr-local-translate\service\config.json
```

Change the fields for the option you chose:

- **Option A: LM Studio (or another local OpenAI-compatible service)**

```json
{
  "backend": "openai",
  "base_url": "http://127.0.0.1:1234",
  "model": "the model ID shown by LM Studio"
}
```

- **Option B: let the addin start and stop llama-server** (write each backslash in JSON paths as `\\`)

```json
{
  "backend": "llama-server",
  "llama_server": "C:\\path\\to\\llama-server.exe",
  "model_path": "C:\\path\\to\\Hy-MT3-1.8B-Q8_0.gguf"
}
```

### Step 3: enable it in ZDSR

Restart ZDSR and open its translation engine settings:

1. Find **`本地翻译`** in the translation engine list.
2. Add the language pair you use (for example, automatic detection to Simplified Chinese).
3. Set **`本地翻译`** as the default engine.

After that, select foreign text, copy it or read it, and use your usual ZDSR translation shortcut; the local model will handle it.

---

## Common settings and glossary

The configuration file is `%LOCALAPPDATA%\zdsr-local-translate\service\config.json`. The commonly changed settings are:

| Key | Default | Description |
|---|---|---|
| `port` | `26610` | Local service port. The addin connects to this port. |
| `backend` | `openai` | Translation backend: `openai` or `llama-server`. |
| `chunk_tokens` | `700` | Approximate token size of each chunk for long text. |
| `temperature` | `0.2` | Sampling temperature; lower is more stable. |
| `request_timeout` | `120` | Maximum wait for one request, in seconds. |
| `idle_minutes` | `10` | With `llama-server`, stop it after this many idle minutes to free GPU memory. |
| `preload` | `false` | Whether to load the translation model immediately when the service starts. |

To fix the translation of proper nouns, copy `glossary.example.txt` to `glossary.txt` in the same directory and add one entry per line in the form `source<TAB>target`. Changes take effect when saved; no service restart is needed.

---

## More documentation

For interface details, other models or troubleshooting, see the detailed English documentation in `docs`:

- [Local service HTTP API (docs/API.md)](docs/API.md)
- [ZDSR addin details and manual build (docs/ADDIN.md)](docs/ADDIN.md)
- [Model selection, memory use and recommended settings (docs/MODELS.md)](docs/MODELS.md)
- [Dependencies and licences (docs/DEPENDENCIES.md)](docs/DEPENDENCIES.md)
- [Troubleshooting (docs/TROUBLESHOOTING.md)](docs/TROUBLESHOOTING.md)

---

## Privacy

The local service listens only on the loopback address `127.0.0.1`. It has no telemetry and does not send text to the cloud.

If you point the `openai` backend's `base_url` at a remote online service, text will be sent to that address. That is no longer a purely local setup; please mind the privacy boundary.

## Contributing

Issues and pull requests are welcome. Before submitting changes, run `python tools/check_repo.py` as a pre-release check.

## Disclaimer

This is an independent third-party open-source project. It is not affiliated with, endorsed by, or officially authorised by ZDSR or its developer, Zhiduo Technology. "争渡" and "ZDSR" are trademarks of their owner.

This repository does not contain any ZDSR binaries, SDK files or icons, and does not contain any code that bypasses ZDSR licensing. Do not add such content to any package or release artifact.

## Licence

This project is released under **Apache-2.0**. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

ZDSR and its addin SDK are proprietary and are not distributed with this repository. Building and using the addin requires a legally installed and licensed copy of ZDSR.
