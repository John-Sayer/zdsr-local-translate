# ZDSR translation addin

The addin uses the documented ZDSR translation addin interface:

- Reference `ZDSRTranslationAddin.dll` from the ZDSR installation directory.
- Implement `ZDSR.TranslationAddin.ITranslationAddin`.
- Place the built DLL in `<ZDSR>\addins\Translation\LocalTranslationAddin\`.

The SDK DLL is proprietary and is **not** included in this repository. You
need a working ZDSR installation to build the addin. This is an independent
third-party project and is not affiliated with or authorized by ZDSR.

## Interface

`ITranslationAddin` has four members:

- `Name` - the engine name shown in ZDSR.
- `Initial()` - called when the addin loads.
- `GetSupportedLanguages()` - the language codes the engine accepts.
- `Translate(src, dest, text)` - returns the translated string.

The addin forwards the text to the local service on `127.0.0.1:26610`.
It does not call any internal ZDSR interface beyond this documented addin
interface.

## Build

Requirements: Windows, .NET SDK 10.0.401 (tested), the .NET Framework 4.8
targeting pack, and ZDSR 26.7 (tested).

```powershell
scripts\build-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

The project targets `net48` and `x86`, matching the ZDSR process.

## Install

Exit ZDSR first; the DLL is locked while ZDSR is running.

```powershell
scripts\install-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

The script:

1. Builds the addin if needed. Build output goes to
   `%LOCALAPPDATA%\zdsr-local-translate-build`, not into the repository.
2. Copies `LocalTranslationAddin.dll` into the ZDSR addin directory.
3. Copies the runtime service to `%LOCALAPPDATA%\zdsr-local-translate` and
   creates `service\config.json` from the example if it does not exist.
4. Writes `service_root.txt` next to the DLL, pointing at the installed
   runtime directory.
5. Copies `start.vbs` to the runtime directory so the addin can start the
   service.

Then edit
`%LOCALAPPDATA%\zdsr-local-translate\service\config.json`, start ZDSR and
choose **本地翻译** as the translation engine in the translation settings.

The optional glossary template is copied to
`%LOCALAPPDATA%\zdsr-local-translate\service\glossary.example.txt`. Rename it
to `glossary.txt` in the same directory to enable it.

## Timeout

The addin allows 180 seconds for a translation request. Long documents are
split into chunks by the service; a large document can take longer than a
short selection.
