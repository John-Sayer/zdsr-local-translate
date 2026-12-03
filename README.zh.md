# ZDSR 本地翻译

[English](README.md) | 简体中文

ZDSR 本地翻译是争渡读屏的本地翻译插件。选中的文字发给本机 `127.0.0.1` 上的小服务，由本地模型翻译后返回争渡；使用本地后端时，文字不离开本机。

插件使用争渡公开的翻译插件接口 `ITranslationAddin`。服务支持任意 OpenAI 兼容的本地后端，或 llama.cpp 的 `llama-server`，所以换模型不用改代码。

文档：[docs/](docs/)（接口、插件、依赖、模型、故障排查）。

## 状态

项目还在早期，接口和配置可能变化。

## 测试环境

在 Windows 11 x64 上实测：争渡读屏 26.7、Python 3.14.7、.NET SDK 10.0.401。
翻译后端用 llama.cpp b11461 和 Hy-MT3-1.8B Q8_0，显卡是 NVIDIA GPU。

完整依赖版本见 [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md)。其他版本可能能用，
但没有实测。

## 运行

安装插件和服务：

```powershell
scripts\install-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

脚本会构建插件、把运行时装到 `%LOCALAPPDATA%\zdsr-local-translate`，再把插件复制到争渡目录。

编辑服务配置：

```text
%LOCALAPPDATA%\zdsr-local-translate\service\config.json
```

把 `backend` 设为 `openai` 或 `llama-server`，再填对应字段。启动争渡，在翻译引擎设置里选 **本地翻译**。

## 模型

已测试的模型是腾讯混元 Hy-MT3-1.8B，Q8_0 量化（Apache-2.0）：

- 模型卡：<https://huggingface.co/tencent/Hy-MT3-1.8B>
- GGUF：<https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF>
- ModelScope：<https://modelscope.cn/models/Tencent-Hunyuan/Hy-MT3-1.8B-GGUF>

换别的模型：改 `model`（openai 后端）或 `model_path`（llama-server 后端）。下载大小、显存占用和推荐参数见 [docs/MODELS.md](docs/MODELS.md)。

## 文档

- [本地服务接口](docs/API.md)
- [插件细节](docs/ADDIN.md)
- [依赖清单](docs/DEPENDENCIES.md)
- [模型说明](docs/MODELS.md)
- [故障排查](docs/TROUBLESHOOTING.md)

## 参与贡献

欢迎提交 issue 和 pull request。发布前请运行 `python tools/check_repo.py`。

## 免责声明

本项目是独立的第三方开源项目，与争渡读屏及其开发者没有隶属、背书或授权关系。
争渡是其权利人的商标。

仓库不包含争渡的二进制文件、SDK 文件、图标，也不包含任何绕过争渡授权机制的
代码。发布产物里也不能加入这些内容。

## 许可证

Apache-2.0。见 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。

争渡 SDK 是专有软件，不随仓库分发；构建和使用插件需要你本机安装并授权争渡读屏。
