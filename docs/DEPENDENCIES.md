# Dependencies

## Runtime

| Component | Version | Required | License | Notes |
|---|---|---|---|---|
| Windows | 11 x64, tested 10.0.26300 | Yes | Proprietary | The addin is a 32-bit .NET Framework DLL. |
| ZDSR | 26.7 (tested; file version 1.7.3.0) | Yes | Proprietary | Not included. Install it separately. |
| Python | 3.14.7 (tested) | Yes | PSF | Standard library only; no pip packages. |
| LM Studio | Estimated (not tested) | One backend required | Proprietary | Optional. Provides an OpenAI-compatible local server. |
| llama.cpp | b11461, CUDA 13.4 build (tested) | One backend required | MIT | Optional. Provides `llama-server.exe`. |
| Translation model | Hy-MT3-1.8B Q8_0 (tested) | Yes | Apache-2.0 | Not included. |

The tested configuration was Windows 11 Pro for Workstations 10.0.26300,
ZDSR 26.7, Python 3.14.7, .NET SDK 10.0.401, llama.cpp b11461 (CUDA 13.4)
and Hy-MT3-1.8B Q8_0 on an NVIDIA GPU.

## Estimated compatibility

Windows 10, Python 3.10-3.13, .NET SDK 6-9, other recent ZDSR 26.x builds,
and other recent llama.cpp CUDA 13.x builds are expected to work but were
not tested. LM Studio and Hy-MT3-1.8B Q4_K_M are also expected to work but
were not tested.

## Build (addin)

| Component | Version | Notes |
|---|---|---|
| .NET SDK | 10.0.401 (tested) | Used by `scripts/build-addin.ps1`. |
| .NET Framework 4.8 targeting pack | 4.8 | The addin targets `net48` and `x86`. |
| ZDSR SDK | From the ZDSR installation | `ZDSRTranslationAddin.dll`; not included. |
| Visual Studio | Optional | MSBuild can be used instead of `dotnet build`. |

## Python packages

None. The service uses only the Python 3.14.7 standard library.
`service/requirements.txt` is intentionally empty.

## What is not included

- ZDSR SDK and binaries
- ZDSR icons and official assets
- llama.cpp binaries
- Model weights
- LM Studio
- Any API keys or account credentials

## Network

The service listens on `127.0.0.1` only. The addin talks to
`127.0.0.1:26610`. There is no telemetry and no cloud call.

If you point the `openai` backend at a remote server, text will leave the
machine; that is outside the local-only design.
