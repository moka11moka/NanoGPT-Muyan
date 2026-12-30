# 交互讲义

[English](README.en.md) · [返回项目首页](../README.md)

## 第 1 课 · 从文字到训练样本

沿着三条红线看下去。`hello world` 里的三个 `l` 都指向编号 2。可模型每次读到 `l`，接下来该猜的字母都一样吗？

![三个 l 共用编号 2，空格对应编号 4](tokenizer-preview.svg)

[打开在线讲义](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)，点一下 `hello world` 里的任意字母，看看它对应哪个编号。

想离线阅读，在 GitHub 打开 [tokenizer.html](tokenizer.html)，点 **Download raw file**。双击下载的文件就能看两节讲义。

点击目录就能跳到想看的段落。读到哪张图，就在图下单步查看或播放这段动画。想听讲解时点「听讲解」，浏览器没有可用语音时，可以直接读图旁的文字。

### [01 · 从字符到 8K 词表](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)

输入 `世界05`，看看课堂版 8K 分词器给它分配了哪些 ID。再输入自己写的一小段话，试试空格、中文和数字怎么切。

对照逐位切分前后的 `05`，再看固定的 BPE 规则怎样把「世界」从 6 个字节合成一个 token。如果两条规则都能用，先用哪一条会影响结果吗？用 `abc` 试一次。最后点选 4K、8K、16K，比较同一批验证文本的 token 数和词嵌入表的参数量。

[用 Notebook 训练自己的 8K 分词器](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)

### [02 · 构造训练样本](https://moka11moka.github.io/NanoGPT-Muyan/#dataset)

回到字符表，先猜猜 `hel` 和 `hell` 后面各是什么。再换成 8K 词表，跟着窗口向右滑动。每次取 5 个 ID，为什么只移动 4 格？把步长改成 5，找出漏掉的那道题。

[用 Notebook 把样本组成一批](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb) · [回到第 1 课](../01_transformer/01_tokenizer_and_dataset/README.md)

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
