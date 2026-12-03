# Models

The service does not bundle model weights and does not hardcode a model name.
It reads the model from `config.json`, so replacing the model does not require
code changes.

The installed service reads
`%LOCALAPPDATA%\zdsr-local-translate\service\config.json`. The repository's
`service/config.example.json` is a template; edit the installed copy.

## Tested model: Tencent Hunyuan Hy-MT3-1.8B Q8_0

Hy-MT3 is a multilingual translation model released by Tencent Hunyuan under
the Apache-2.0 license.

- Model card: <https://huggingface.co/tencent/Hy-MT3-1.8B>
- GGUF files: <https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF>
- ModelScope (China): <https://modelscope.cn/models/Tencent-Hunyuan/Hy-MT3-1.8B-GGUF>
- License: Apache-2.0
- Tested file: `Hy-MT3-1.8B-Q8_0.gguf` (about 1.91 GB)
- Other GGUF size: Q4_K_M about 1.35 GB, estimated to work but not tested
- Maximum context: 8192 tokens
- Languages: 102
- Prompt used by this service: `将以下文本翻译为{target}，注意只需要输出翻译后的结果，不要额外解释：`
- Upstream sampling suggestion: temperature 0.7, top_p 0.6, top_k 20,
  repetition penalty 1.05

The service defaults to temperature 0.2 for stable screen-reader output. It
sends `temperature`, `top_p` and `max_tokens`; `top_k` and the repetition
penalty are not sent, so the same request works with OpenAI-compatible
backends that reject unknown fields.

Memory: Q8_0 needs about 2 GB of GPU memory. Q4_K_M needs about 1.4 GB and
is estimated to work, but was not tested. CPU inference works but is slower.
The tested GPU was an NVIDIA GPU.

## Use it with LM Studio (openai backend)

1. Download a GGUF file.
2. Put it in LM Studio's model directory and load it.
3. Enable LM Studio's local server (default `http://127.0.0.1:1234`).
4. In `service/config.json`:

   ```json
   {
     "backend": "openai",
     "base_url": "http://127.0.0.1:1234",
     "model": "the model id shown by LM Studio"
   }
   ```

5. Start the service and translate a short sentence.

## Use it with llama-server

1. Download a GGUF file and a llama.cpp build.
2. In `service/config.json`:

   ```json
   {
     "backend": "llama-server",
     "llama_server": "C:\\path\\to\\llama-server.exe",
     "model_path": "C:\\path\\to\\Hy-MT3-1.8B-Q8_0.gguf",
     "context": 2048
   }
   ```

   `context` can be raised to 8192 if the GPU has enough memory. A smaller
   context saves memory; the service splits long text anyway.

3. Start the service. It launches llama-server on demand and stops it after
   `idle_minutes` of inactivity.

The tested llama.cpp build is b11461 (CUDA 13.4). LM Studio is estimated to
work through its OpenAI-compatible backend but was not tested.

## Use another model

No code changes are needed.

- **openai backend**: load any chat model in LM Studio or another
  OpenAI-compatible server, then set `model` to its model id.
- **llama-server backend**: point `model_path` at any compatible GGUF chat
  model and set `context` to its maximum context.

The model must support chat completions and follow the translation prompt.
A dedicated translation model usually gives better results than a general
chat model. If the model has a smaller context, lower `chunk_tokens`.

After changing the model, restart the service and test:

1. A short sentence.
2. A long paragraph (to exercise chunking).
3. A sentence containing a glossary term.

## Quantization

- `Q8_0`: best quality, about 1.9 GB.
- `Q4_K_M`: smaller, about 1.35 GB, slightly lower quality.
- Choose the largest quantisation that fits your GPU memory.

## Quality notes

Machine translation still makes mistakes, especially with names,
abbreviations and ambiguous sentences. Keep the original text available when
accuracy matters.
