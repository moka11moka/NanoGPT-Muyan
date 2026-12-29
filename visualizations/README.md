# 交互动画

[English](README.en.md) · [返回项目首页](../README.md)

## 第 1 课 · 一份动画，两个练习

![字符、编号和词表的对应关系](tokenizer-preview.svg)

在 GitHub 打开 [tokenizer.html](tokenizer.html)，点 **Download raw file**，双击下载的文件。已经下载仓库的话，直接打开本地文件。两部分都能离线播放。「听讲解」使用本地语音，没有可用语音时可以看字幕。

| 动画 | 试一试 | 写代码 |
| --- | --- | --- |
| [01 · 从字符到 8K 词表](tokenizer.html#tokenizer) | 先看预分词怎么拆开 `05`，再交换 `abc` 的 BPE 规则。点「训练 8K」，跟着 5 次合并，看「世界」的 6 个字节怎样变成 ID `4741`。 | [Notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) |
| [02 · 构造训练样本](tokenizer.html#dataset) | 隐藏目标，猜猜 `hel` 和 `hell` 后面各是什么。点「组批」，把步长从 4 改成 5，看看漏了哪道题。 | [Notebook](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb) |

用左右方向键逐步查看，空格键播放或暂停。[回到第 1 课](../01_transformer/01_tokenizer_and_dataset/README.md)

## 接下来计划做的 10 个实验

| 主题 | 试着改一处 | 观察什么 |
| --- | --- | --- |
| Embedding · 词嵌入 | 把 `hello` 的第二个 `l` 换成 `o` | 查到的是嵌入表的哪一行？向量怎么变？ |
| Attention · 注意力 | 训练时关掉因果遮罩 | 模型能看到后面的答案吗？注意力权重怎么变？ |
| RoPE · 旋转位置编码 | 把 Q 和 K 都往后移两格 | 两个向量各自旋转后，点积变了吗？ |
| FFN · 前馈网络 | 切换激活函数 | 哪些值在升维后被保留？降维后输出如何变化？ |
| Residual · 残差连接 | 接通或断开残差支路 | 哪一层的梯度变化最大？ |
| RMSNorm · 归一化 | 把输入放大 10 倍 | 输出也会放大 10 倍吗？ |
| Backpropagation · 反向传播 | 从损失开始逐步往回走 | 两条路径传回的梯度如何相加？ |
| AdamW · 优化器 | 从同一点分别运行 SGD 和 AdamW | 参数每一步往哪走，走多远？ |
| KV Cache · 键值缓存 | 逐个生成 token | 哪些 K 和 V 能复用，哪些需要重新计算？ |
| GRPO · 组内相对策略优化 | 给同一道题的所有回答打相同的分 | 组内优势还能区分这些回答吗？ |
