# 项目进度与架构计划

## 1. 核验结论

- 核验时间：2026-04-14
- 核验方式：通读当前仓库全部源代码、测试与现有 README，并执行测试命令 `python -m unittest discover -s tests`
- 核验结果：测试全部通过，共 3 项，用例结果为通过
- 当前仓库已实现的能力与代码一致，项目现阶段更准确的定位是“EPUB 元数据提取与导出 MVP”，而不是完整的 EPUB 编辑器

## 2. 当前已完成成果

### 2.1 EPUB 解析核心

- 已实现直接读取 `.epub` ZIP 包
- 已实现读取 `META-INF/container.xml` 并解析 OPF 包文档路径
- 已实现从 OPF `metadata` 节点提取标题与作者
- 已实现作者顺序保留与重复作者去重
- 已实现对缺失 `container.xml`、缺失 OPF、无效 XML、无效 ZIP 的明确报错

### 2.2 输出能力

- 已实现将解析结果渲染为稳定的 Markdown 文本
- 已实现默认输出到同目录下的 `.metadata.md` 文件

### 2.3 交互入口

- 已实现命令行入口，可读取 EPUB 并导出 Markdown
- 已实现 Tkinter 图形界面，可打开 EPUB、查看元数据、临时修改标题与作者，并导出 Markdown
- 当前 GUI 中的修改仅作用于导出的 Markdown，不会写回 EPUB 文件本身

### 2.4 测试覆盖

- 已覆盖“读取标题与多作者”场景
- 已覆盖“缺失 `META-INF/container.xml` 的错误提示”场景
- 已覆盖 Markdown 中作者列表渲染场景

## 3. 当前架构拆解

### 3.1 模块边界

- `epub_editor/epub.py`：核心解析层，负责 ZIP 读取、container 定位、OPF 元数据解析与错误封装
- `epub_editor/markdown.py`：序列化层，负责 Markdown 路径约定、文本渲染与写盘
- `epub_editor/cli.py`：命令行入口层，负责参数解析与调用核心能力
- `epub_editor/gui.py`：桌面界面层，负责 Tkinter 交互与导出流程
- `epub_editor/__main__.py`：模块启动入口
- `epub_editor/__init__.py`：对外导出公共 API
- `tests/test_epub_metadata.py`：基于临时构造 EPUB 的单元测试

### 3.2 当前数据流

1. 输入 EPUB 路径
2. 打开 ZIP 包并读取 `META-INF/container.xml`
3. 解析 OPF 包文档路径
4. 读取 OPF `metadata`
5. 生成 `EpubMetadata`
6. 由 CLI 或 GUI 将 `EpubMetadata` 导出为 Markdown

### 3.3 当前架构优点

- 核心解析逻辑与 CLI、GUI 分离，后续可继续复用
- 标准库优先，离线环境可运行，项目依赖非常轻
- 错误路径较明确，适合作为下一阶段功能扩展的基础
- 测试不依赖仓库内固定样例文件，可重复、可隔离执行

### 3.4 当前缺口与限制

- 项目名中含有“editor”，但当前尚未实现对 EPUB 的回写编辑
- 当前数据模型只覆盖标题和作者，尚未覆盖标识符、语言、出版社、封面、manifest、spine、toc 等信息
- GUI 只是导出辅助界面，不具备保存回 EPUB、差异预览和编辑事务控制
- 还没有批量处理、日志分层、持续集成、打包发布与跨平台分发方案
- 测试主要覆盖 happy path 和单个错误分支，边界场景仍偏少

## 4. 架构计划

### 4.1 阶段一：夯实元数据能力基线

目标：把“读取并导出元数据”做成稳定可扩展的基础层。

- 扩展 `EpubMetadata` 或新增更完整的包文档模型，补充语言、标识符、出版社、日期等字段
- 增加对缺失 metadata、无标题、重复作者、命名空间变体、多 rootfile 等场景的测试
- 统一 CLI 与 GUI 的错误文案、状态输出与成功提示
- 将 Markdown 渲染规则明确为稳定契约，避免后续输出格式频繁变化

### 4.2 阶段二：引入可编辑的文档模型

目标：从“读取结果”升级为“可回写的文档表示”。

- 新增 OPF 文档模型，例如 `PackageDocument` 或 `EditableMetadata`
- 保留原始 XML 结构、命名空间与必要顺序信息，避免回写时破坏文档
- 将“解析”“编辑”“校验”“序列化回 XML”拆成独立职责
- 明确哪些字段允许无损往返，哪些字段在当前阶段仍只读

### 4.3 阶段三：实现 EPUB 回写链路

目标：真正具备“editor”能力。

- 增加安全写回流程：解包或临时 ZIP 重写、校验成功后原子替换
- 将 GUI 中的编辑结果落回 OPF，而不只是导出 Markdown
- 在回写前执行结构校验，避免生成损坏 EPUB
- 为回写流程补充集成测试与失败回滚策略

### 4.4 阶段四：抽离应用服务层

目标：为 CLI、Tkinter GUI 和未来桌面前端提供统一用例接口。

- 引入服务层，例如“读取元数据”“导出 Markdown”“更新包文档”“保存 EPUB”四类用例
- 让展示层只负责输入输出，不直接操作底层 XML 与 ZIP
- 抽象统一结果对象与错误对象，减少 CLI/GUI 分叉逻辑
- 为未来 Electron + React 前端预留稳定的本地服务接口

### 4.5 阶段五：产品化与工程化

目标：让项目从原型进入可持续迭代状态。

- 增加 CI，自动执行单元测试与基础静态检查
- 补充示例文档、发布说明、版本策略与变更记录
- 根据目标用户决定是否加入批处理、目录扫描、封面提取、元数据比较等能力
- 评估 Tkinter MVP 与未来 Electron + React 形态之间的迁移边界

## 5. 建议的目标分层

下面是后续演进时更稳妥的目标结构，当前不必一次性全部落地：

```text
epub_editor/
  core/
    epub.py
    opf.py
    models.py
    errors.py
  services/
    metadata.py
    export.py
    save.py
  presenters/
    cli.py
    gui.py
  exporters/
    markdown.py
  __main__.py
```

其中：

- `core` 负责 EPUB 与 OPF 的读写、校验和领域模型
- `services` 负责组合业务流程
- `presenters` 负责 CLI、Tkinter 或未来前端交互
- `exporters` 负责 Markdown 等外部输出格式

## 6. 近期优先级建议

1. 先补齐元数据字段与测试，再讨论 UI 扩展
2. 明确“导出 Markdown”和“写回 EPUB”是两条不同能力链路
3. 在实现回写前，不建议继续放大 GUI 编辑功能，以免产品定位继续偏移
4. 在 Tkinter 仍为 MVP 的阶段，应尽量把新逻辑继续沉到共享模块，而不是界面代码里

## 7. 本次更新产物

- 新增本文件，用于记录当前核验结果与架构计划
- 更新 README，使其与当前代码实现边界保持一致，并改为中文主导说明