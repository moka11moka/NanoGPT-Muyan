# NanoGPT-Muyan · 项目目标与教学原则

## 每次在本项目新开会话

1. 开始任务前，先阅读本文件和 [NanoGPT-Muyan 课程设计规范](skills/muyan-lesson/SKILL.md)（`$muyan-lesson`）。即使工具没有自动发现这份规范，也直接读取仓库里的文件。无需作者重复指定。课程编写、审校、演示和发布都遵循它。纯训练工程任务按模块要求执行。
2. 改课程前，先弄清上一节留下了什么、这次要让学生亲手做出什么、下一节会怎么用。保持章节紧凑，保留知识点、推导和练习。用一个具体例子贯穿导读、动画和代码。
3. 涉及课程内容、目录或视觉效果时，先启动或复用下方的实时预览，把正在修改的页面链接发给作者。只讨论方案、只读问答或纯训练工程无需启动服务。

## 我们要一起做出什么

作者边学边写 Transformer 教程，学生跟着从零手写并训练一个小 GPT。先通过预训练让它续写短文，再通过中训和指令微调（SFT）学会按要求答题，最后用程序判分，通过强化学习（RL）从反馈中改进。课程的进度看学生亲手做出了什么、能否解释结果。

## 怎么教

- **先跑通，再深入。** 给出能手算的小例子，让学生先猜、再写、再核对。把作者自己踩过的坑变成学生能复现的对照实验。清楚区分预期结果和实际跑过的结果。
- **从上一步遇到的问题讲起。** 每引入一个概念，先让学生看到原来的做法在哪儿遇到了困难，再演示解决方法，给出能手算或运行核对的结果。用这个结果引出下一步。比如给 `hello world` 编好号后，换成 `hello 世界`，让学生找出第一个查不到的字符，再试试 UTF-8。两个汉字能还原了，却占了 6 个字节。哪些相邻字节可以合并？
- **用同一个例子串起相关知识点。** 比如用 `hello` 把字符编号、下一字符预测和 Embedding 串起来。能用动画讲清楚的过程，让学生能暂停、单步查看或改一个输入。
- **代码逐课复用。** 把自己写好的函数从 Notebook 整理到对应的 `.py`，下一节接着用。保留给学生动手写的空白代码格和已有代码。新开 Notebook 时讲清需要什么输入，让单独学习的人也能开始。
- **合并章节，不删知识点。** 按学生最终能做出的东西组织章节，用清楚的目录名标明动手任务。能在一个连续实验里讲清的步骤放在一起，避免每个术语都单开一节。合并时逐项核对原有的知识点、练习和验收结果。正文保留理解和完成任务需要的原理与实验，选读用于拓展。第 1 课要实际训练 BPE 词表，用它构造一批样本。第 14 课再把这套方法用于预训练规模的语料。
- **保持中英文同步。** README、Notebook 和交互动画使用一致的例子、编号、预期输出和阅读顺序。调整目录时一起更新课程索引、相对路径和 Colab 入口，检查练习能衔接、动画能操作。
- **让图跟着问题出现。** README 用一个能手算的例子引出问题，讲义在对应段落演示变化，Notebook 留给学生改条件、运行、验证。动画只移动正在变化的对象，停下来也能看懂。避免把同一份长文复制三遍。
- **让人能停下来看懂。** 讲义沿用纸色、衬线标题、等宽数字，用细线和留白分组。朱红指向当前操作，绿色标记结果，配合文字或位置变化。读者能单步、暂停、回看和修改输入。兼顾手机、键盘和减少动态效果的偏好。

## 发布前预览

- 统一入口为 [本地课程预览](http://127.0.0.1:8765/)。先检查服务是否可用。Mac 上双击 `tools/preview.command` 会启动或重新打开它。命令行从仓库根目录运行 `python3 tools/preview_lesson.py --serve`，使用有 `markdown_it` 和 `pygments` 的 Python 环境。去掉 `--serve` 可生成仓库内离线快照 `outputs/lesson-preview.html`。
- 左侧对照课名和文件夹层级，右侧检查当前目录已有的 README、学习路线、Notebook 与交互讲义。切换中英文和桌面、手机宽度，核对章节跳转、数字、图序及练习入口。Notebook 在本页只读，Colab 链接读取远端 main。
- 编号课程目录下的 `README[.en].md`、`LEARNING_PATH[.en].md` 和 Notebook 随保存自动更新。新增独立交互讲义时，同步接入预览和发布流程并检查深链接。未写成文件的课程计划保留在阶段导读里。

本地预览与 [学生课程网站](https://moka11moka.github.io/NanoGPT-Muyan/) 共用 `tools/preview.html` 和同一套课程目录、README、Notebook、交互讲义。设备模拟和保存后自动刷新只在本机启用。学生可在网页阅读 Notebook、下载原文件或打开 Colab 运行。作者要先看效果时，等他选定再推送。

发布前用 `python3 -m unittest discover -s tools -p 'test_preview_lesson.py'` 运行检查，再用 `python3 tools/preview_lesson.py --build-site outputs/NanoGPT-Muyan` 构建到空目录。从上一级目录启动静态服务，按 `/NanoGPT-Muyan/` 子路径检查图、词表、下载、旧动画链接和中英文跳转。main 更新会自动构建并部署 GitHub Pages。合入后核对线上版本和入口。

## Reading lists for new lessons

- End each lesson with `课后阅读` in Chinese and `Further reading` in English. Keep the two lists in the same order in the lesson README, notebook and interactive demo. Link the list from the course index.
- Start with an approachable blog post or worked example related to the exercise. Follow with the official documentation and source code readers can compare against their own implementation. Put the relevant original papers and technical reports under optional reading.
- Give each link a concrete reason to open it. Name the question it answers and the exact section, figure, algorithm or source lines to inspect. Pin code links to a commit. Include an official translation when available.
- Open and check each source before publishing. Keep only the material that helps with this lesson. Preserve the learner's exercise cells and code.
- Follow the [Chinese](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.md#课后阅读) and [English](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.en.md#further-reading) examples from the tokenizer lesson.
