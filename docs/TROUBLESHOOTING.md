# Troubleshooting

## The service does not start

- Check that Python 3.14.7 (the tested version) is installed:
  `python --version`.
- Start it manually to see the error:

  ```powershell
  python service\server.py
  ```

- Make sure port 26610 is free.
- Check `service_root.txt` next to the addin DLL. It must point to the
  installed runtime directory (`%LOCALAPPDATA%\zdsr-local-translate` by
  default), which contains `service\server.py` and `start.vbs`.

## Connection reset (WinError 10054)

The local backend may restart while a model loads or while it switches
models. The service retries with backoff and opens a new connection for each
attempt. If the error persists:

- Make sure only one copy of the service is running.
- If you use LM Studio, check that its local server is enabled and the model
  is loaded.
- Avoid running the service and another client that repeatedly switches the
  same backend model at the same time.

## Context overflow

The service splits long text into chunks of `chunk_tokens` (default 700).
If you see context errors, lower `chunk_tokens` or raise the backend context
size (`context` for the `llama-server` backend; the model context setting in
LM Studio for the `openai` backend).

## The model is slow or does not load

- Check the model path in `config.json`.
- For the `llama-server` backend, confirm that `llama-server.exe` supports the
  model format and that the GPU has enough memory.
- The first request after an idle period includes model loading time.
- With the `llama-server` backend, the service stops the model after
  `idle_minutes` of inactivity to free memory.
- The tested llama.cpp build is b11461 (CUDA 13.4). Very new NVIDIA GPUs
  need a recent CUDA build.

## The addin reports a timeout

The addin waits up to 180 seconds. Very large documents can exceed this.
Split the text into smaller selections or increase `chunk_tokens` carefully
while keeping it inside the model context.

## Proxy interference

The addin and the service talk to `127.0.0.1` and set `Proxy = null` / bypass
the system proxy. If you use a system-wide proxy, make sure localhost is in
its bypass list.

## Logs

The service prints one line per request to standard output. When started with
`pythonw.exe`, redirect its output to a file if you need to inspect it:

```powershell
pythonw service\server.py > service\service.log 2>&1
```
