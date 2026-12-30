# 交互讲义

[English](README.en.md) · [返回项目首页](../README.md)

## 第 1 课 · 从文字到训练样本

遮住 `hello world` 末尾的 `ld`。读到 `hello wor`，小 GPT 能一次补完吗？

![三个 l 共用编号 2，空格对应编号 4](tokenizer-preview.svg)

[打开在线讲义](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)，点一个 `l`。沿图里的三条红线看，为什么三个位置共用编号 2？

离线阅读时，在 GitHub 打开 [tokenizer.html](tokenizer.html)，点 **Download raw file**，双击下载的文件。

用目录跳转，在图下单步查看或播放。点「听讲解」可朗读，浏览器不支持时可读图旁的文字。

### [01 · 从字符到 8K 词表](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)

用 `世界05` 和自己的短文试试 8K 分词器。空格、汉字和数字各占几格？

开关「数字逐位切分」，观察 `05`。跟着 BPE 看「世界」的 6 个字节怎样合成一格，再用 `abc` 比较两种合并顺序。对照 4K、8K、16K 词表的验证集 token 数和词嵌入参数量。

最后回到 `hello world`。课堂版 8K 分词器给出了 5 个 ID。

[用 Notebook 训练自己的 8K 分词器](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)

### [02 · 构造训练样本](https://moka11moka.github.io/NanoGPT-Muyan/#dataset)

图 1 沿用这 5 个 ID。错开一格，能出哪 4 道续写题？想手算时切到「字符 · hello」，比较 `hel` 和 `hell` 的答案。

窗口每次取 5 格，为什么只移 4 格？试试步长 5，找出漏掉的预测。到图 6 切换「训练时」和「续写时」，看看哪一步需要答案。下一课再看 Embedding 怎样把输入 ID 变成向量。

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
