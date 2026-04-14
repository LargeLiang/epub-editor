# epub-editor

`epub-editor` 当前是一个面向 EPUB 元数据读取的 MVP 项目。仓库已经实现：读取 `.epub` 文件、解析包文档中的标题与作者、通过命令行或 Tkinter 图形界面查看结果，并导出为 Markdown。

需要明确的是，当前版本还不是完整的 EPUB 编辑器。GUI 中的编辑动作只会影响导出的 Markdown，不会把改动写回 EPUB 文件。

长期目标仍然可以演进到更完整的桌面编辑器形态，但现阶段代码以 Python 标准库为主，优先保证离线环境可运行、结构清晰、便于后续扩展。

## 当前状态

- 当前定位：EPUB 元数据提取与导出工具
- 当前实现：EPUB 解析核心 + Markdown 导出 + CLI + Tkinter GUI
- 当前验证：测试套件已通过，命令为 `python -m unittest discover -s tests`
- 当前边界：尚未实现回写 EPUB、内容编辑、批量处理与正式桌面发布流程

## 已实现能力

- 读取 `.epub` ZIP 包中的 `META-INF/container.xml`
- 解析 OPF 包文档路径
- 提取标题与作者列表
- 保持作者顺序并去重
- 将提取结果导出为 Markdown
- 提供命令行和桌面界面两种使用方式
- 对缺失关键文件、无效 XML、无效 ZIP 提供明确错误信息

## 项目结构

```text
epub_editor/
	__init__.py
	__main__.py
	cli.py
	epub.py
	gui.py
	markdown.py
tests/
	test_epub_metadata.py
README.md
progress.md
pyproject.toml
```

## 架构概览

### 核心解析层

- `epub_editor/epub.py` 负责读取 EPUB、解析 `container.xml`、定位 OPF 并提取元数据
- `EpubMetadata` 是当前阶段的共享数据对象
- `EpubMetadataError` 用于向上层暴露明确的解析错误

### 输出层

- `epub_editor/markdown.py` 负责 Markdown 文本生成与写盘
- 默认输出文件名为同路径下的 `.metadata.md`

### 入口层

- `epub_editor/cli.py` 负责命令行参数解析与流程编排
- `epub_editor/gui.py` 负责 Tkinter 图形界面
- `epub_editor/__main__.py` 支持通过 `python -m epub_editor` 启动

### 测试层

- `tests/test_epub_metadata.py` 使用临时生成的 EPUB 样本进行测试
- 当前覆盖读取标题与作者、缺失 container 报错、Markdown 渲染三类场景

## 使用方式

### 运行要求

- Python 版本：`>= 3.13`
- 当前无第三方运行时依赖

### 启动图形界面

```powershell
python -m epub_editor --gui
```

也可以附带 EPUB 路径作为初始文件：

```powershell
python -m epub_editor .\path\to\book.epub --gui
```

### 命令行导出 Markdown

```powershell
python -m epub_editor .\path\to\book.epub --output .\book.metadata.md
```

如果省略 `--output`，程序会在 EPUB 同目录下生成一个类似 `book.metadata.md` 的文件。

如需在终端同时打印生成内容，可加上 `--print-markdown`：

```powershell
python -m epub_editor .\path\to\book.epub --print-markdown
```

### 运行测试

```powershell
python -m unittest discover -s tests
```

本次核验中，上述测试命令执行结果为 3 项全部通过。

## 当前限制

- 不会把 GUI 中修改后的标题或作者写回 EPUB
- 当前只处理标题和作者，未覆盖更完整的 OPF 元数据字段
- 当前没有批处理流程，也没有正式打包发布方案
- 目前的 GUI 更适合作为验证共享核心逻辑的 MVP 外壳

## 后续规划

下一阶段建议优先完成以下事项：

1. 扩展元数据模型与测试覆盖
2. 设计可回写的 OPF 文档模型
3. 实现安全的 EPUB 回写链路
4. 抽离更稳定的服务层，为未来桌面前端复用做准备

更详细的阶段计划、核验结论和架构建议见 [progress.md](progress.md)。
