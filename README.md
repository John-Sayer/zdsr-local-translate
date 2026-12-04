# 争渡读屏本地翻译插件（zdsr-local-translate）

简体中文 | [English](README.en.md)

这是一个给争渡读屏用的**本地离线翻译插件**。

装好之后，你在争渡里按快捷键翻译选中的文字、剪贴板或缓冲区时，内容只会发给你自己电脑上的本地模型处理，再把译文读给你听。只要使用本地模型，文字不会离开你的电脑，也不用买在线翻译接口额度。

---

## 它有什么特点

- **纯本地翻译**：基于争渡公开的翻译插件接口（`ITranslationAddin`），把文字发给本机 `127.0.0.1:26610` 的轻量服务完成翻译。
- **不挑模型，换模型不用改代码**：既可以连 LM Studio 等任意 OpenAI 兼容的本地服务，也可以让插件按需自动启动和关闭 llama.cpp 的 `llama-server`，平时不占内存和显存。
- **零额外 Python 包依赖**：后台服务只用 Python 自带的标准库，不用 `pip install` 一堆第三方包，安装非常轻巧。
- **长文本自动分段 + 支持术语表**：大段外文会自动按行和句子切分后逐段翻译，不容易超长报错；还可以自己配术语表，统一专有名词译法。

---

## 动手前需要准备什么

这是一个早期开源项目，后续配置项和接口还可能会调整。开始前，请确认电脑上有下面这些东西：

- **系统与读屏**：64 位 Windows 10 或 Windows 11，以及已安装并正常授权的争渡读屏（需支持翻译插件）。
- **基础工具**：Python 3（用来跑本地翻译服务）、.NET SDK 和 .NET Framework 4.8 Targeting Pack（仅在编译插件 DLL 时用到）。
- **翻译后端和模型（二选一）**：
  - **方案 A（LM Studio 等本地软件）**：在 LM Studio 里下载并加载一个翻译模型，开启本地服务器（默认地址 `http://127.0.0.1:1234`）。
  - **方案 B（llama.cpp 自动托管）**：下载 llama.cpp（内含 `llama-server.exe`）和一个 GGUF 格式的翻译模型，由本插件需要翻译时自动启动、闲置一段时间后自动退出。

### 推荐的翻译模型

我们实测效果较好的是腾讯混元开源的 **Hy-MT3-1.8B**（Apache-2.0 协议，实测使用 `Q8_0` 量化，约 1.91 GB，显存占用约 2 GB）：

- Hugging Face 模型主页：<https://huggingface.co/tencent/Hy-MT3-1.8B>
- Hugging Face GGUF 下载：<https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF>
- 国内 ModelScope 下载：<https://modelscope.cn/models/Tencent-Hunyuan/Hy-MT3-1.8B-GGUF>

你也可以换成其他支持对话补全（Chat Completions）的本地模型，不用改一行代码，只要在配置文件里改模型名或模型路径即可。显存占用和推荐参数见 [docs/MODELS.md](docs/MODELS.md)。

### 我们的实测环境

以下环境经过完整实测；其他相近版本通常也能用，但未逐一测试：

- 系统：Windows 11 x64
- 争渡读屏：26.7
- 运行与编译环境：Python 3.14.7、.NET SDK 10.0.401
- 翻译后端：llama.cpp b11461 + Hy-MT3-1.8B（Q8_0 量化，NVIDIA 显卡）

完整依赖与许可证见 [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md)。

---

## 一步一步安装

> **注意**：安装前请**先完全退出争渡读屏**。争渡运行时会锁住插件文件，不退出会导致复制失败。

### 第一步：下载代码并运行安装脚本

打开 PowerShell，先进入本项目目录，然后运行安装脚本。如果你的争渡读屏不在默认位置，把 `-ZdsrDir` 后面的路径改成你的实际安装目录：

```powershell
git clone https://github.com/John-Sayer/zdsr-local-translate.git
cd zdsr-local-translate

scripts\install-addin.ps1 -ZdsrDir "C:\Program Files (x86)\zdsr\zdsr"
```

脚本会自动编译插件、把后台服务安装到 `%LOCALAPPDATA%\zdsr-local-translate`，再把编译好的插件复制到争渡目录。

### 第二步：填写翻译配置

用记事本打开安装好的配置文件（注意：改的是下面这份已安装的文件，不是代码仓库里的 `service\config.example.json` 模板）：

```text
%LOCALAPPDATA%\zdsr-local-translate\service\config.json
```

按你选的方案，修改对应的几项：

- **方案 A：对接 LM Studio（或其它 OpenAI 兼容本地服务）**

```json
{
  "backend": "openai",
  "base_url": "http://127.0.0.1:1234",
  "model": "这里填 LM Studio 里显示的模型 ID"
}
```

- **方案 B：让插件自己启停 llama-server**（注意 JSON 路径里的反斜杠要写双斜杠 `\\`）

```json
{
  "backend": "llama-server",
  "llama_server": "C:\\path\\to\\llama-server.exe",
  "model_path": "C:\\path\\to\\Hy-MT3-1.8B-Q8_0.gguf"
}
```

### 第三步：在争渡读屏里启用

重新启动争渡读屏，打开争渡的翻译引擎设置：

1. 在翻译引擎列表里找到 **`本地翻译`**。
2. 添加你常用的语言组合（例如“自动识别”翻译到“简体中文”）。
3. 把 **`本地翻译`** 设为默认引擎。

之后选中外文、复制外文或听读外文时，按你平时熟悉的争渡翻译快捷键就可以直接用本地模型翻译了。

---

## 常用配置与术语表

配置文件位于 `%LOCALAPPDATA%\zdsr-local-translate\service\config.json`，常见可调项如下：

| 配置项 | 默认值 | 作用说明 |
|---|---|---|
| `port` | `26610` | 本地服务监听端口，插件固定连接这个端口 |
| `backend` | `openai` | 翻译后端，填 `openai` 或 `llama-server` |
| `chunk_tokens` | `700` | 长文本自动分段时，每段大约多少 token |
| `temperature` | `0.2` | 采样温度，越低译文越稳定 |
| `request_timeout` | `120` | 单次请求最长等待多少秒 |
| `idle_minutes` | `10` | 使用 `llama-server` 时，闲置几分钟自动关闭释放显存 |
| `preload` | `false` | 后台服务启动时是否立刻预加载翻译模型 |

如果你希望某些专有名词固定译法，可以把同目录下的 `glossary.example.txt` 复制改名为 `glossary.txt`，按 `原文<Tab>译文` 的格式一行写一条。保存后会自动生效，无需重启服务。

---

## 进阶文档

需要查看接口细节、更换模型或排查问题，可以看 `docs` 目录下的英文详细文档：

- [本地服务 HTTP 接口（docs/API.md）](docs/API.md)
- [争渡插件细节与手动构建（docs/ADDIN.md）](docs/ADDIN.md)
- [模型选择、显存占用与推荐参数（docs/MODELS.md）](docs/MODELS.md)
- [依赖清单与许可证（docs/DEPENDENCIES.md）](docs/DEPENDENCIES.md)
- [常见问题与故障排查（docs/TROUBLESHOOTING.md）](docs/TROUBLESHOOTING.md)

---

## 隐私说明

本地服务只监听本机回环地址 `127.0.0.1`，没有遥测上报，也不会主动把文字发往云端。

如果你自己把 `openai` 后端的 `base_url` 指向了远程在线服务，文字就会发往你填的那个远程地址，这就不属于纯本地运行范围，请自行注意隐私边界。

## 参与贡献

欢迎提交 Issue 反馈问题或提交 Pull Request 改进代码。提交改动前，请运行一次 `python tools/check_repo.py` 做发布前检查。

## 免责声明

本项目是独立的第三方开源项目，与争渡读屏及其开发商（之多科技）没有任何隶属、背书或官方授权关系。“争渡”和“ZDSR”是其权利人的商标。

本仓库不包含任何争渡读屏的二进制文件、SDK 文件或图标，也不包含任何绕过争渡软件授权机制的代码；任何打包或发布产物中也不得加入这些内容。

## 开源许可证

本项目采用 **Apache-2.0** 协议开源，详情见 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。

争渡读屏及其插件 SDK 属于专有软件，不随本仓库分发。构建和使用本插件需要你在本机合法安装并授权使用争渡读屏。
