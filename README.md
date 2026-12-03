# ZDSR Local Translate

English | [简体中文](README.zh.md)

ZDSR Local Translate is a local translation addin for the ZDSR screen reader. It sends selected text to a small service on `127.0.0.1`, translates it with a local model, and returns the result to ZDSR. With a local backend, no text leaves the machine.

The addin uses the documented ZDSR translation addin interface (`ITranslationAddin`). The service supports any OpenAI-compatible local backend or a llama.cpp `llama-server`, so the model can be replaced without code changes.

Documentation: [docs/](docs/) (API, addin, dependencies, models, troubleshooting).

## Status

This is an early project. Interfaces and configuration may change.

## Tested environment

Tested on Windows 11 x64 with ZDSR 26.7, Python 3.14.7 and .NET SDK
10.0.401. The translation backend was llama.cpp b11461 with Hy-MT3-1.8B Q8_0
on an NVIDIA GPU.

Exact dependency versions are in [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md).
Other versions may work but have not been tested.

## Run

Install the addin and service:

```powershell
scripts\install-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

The script builds the addin, installs the runtime to
`%LOCALAPPDATA%\zdsr-local-translate`, and copies the addin into ZDSR.

Edit the service configuration:

```text
%LOCALAPPDATA%\zdsr-local-translate\service\config.json
```

Set `backend` to `openai` or `llama-server`, then fill the matching fields.
Start ZDSR and choose **本地翻译** as the translation engine.

## Models

The tested model is Tencent Hunyuan Hy-MT3-1.8B, Q8_0 quantisation
(Apache-2.0):

- Model card: <https://huggingface.co/tencent/Hy-MT3-1.8B>
- GGUF: <https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF>
- ModelScope: <https://modelscope.cn/models/Tencent-Hunyuan/Hy-MT3-1.8B-GGUF>

To use another model, change `model` (openai backend) or `model_path`
(llama-server backend). See [docs/MODELS.md](docs/MODELS.md) for download
sizes, memory use and recommended settings.

## Documentation

- [Local service API](docs/API.md)
- [Addin details](docs/ADDIN.md)
- [Dependencies](docs/DEPENDENCIES.md)
- [Models](docs/MODELS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## Contributing

Issues and pull requests are welcome. Run `python tools/check_repo.py` before
publishing changes.

## Disclaimer

This is an independent third-party project. It is not affiliated with,
endorsed by, or authorized by ZDSR or its developer. ZDSR is a trademark of
its owner.

The repository does not include ZDSR binaries, SDK files, icons, or any code
that bypasses ZDSR licensing. Release artifacts must not add them.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

The ZDSR SDK is proprietary and is not included. You need a licensed ZDSR
installation to build and use the addin.
