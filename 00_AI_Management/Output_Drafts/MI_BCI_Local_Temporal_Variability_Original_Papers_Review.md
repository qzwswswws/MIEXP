# MI/BCI 局部时间变异性原文复核

## 目的

基于已经放入 `Input_Buffer` 的原文，直接回答下面几个问题：

1. 这些论文描述的是否是和我们当前观察到的**同一个现象**。
2. 是否有论文做了**横向多方法对比**，并发现同一局部时间段/试次上多方法会一起变差。
3. 是否有论文明确指出：应当识别并剔除某些**普遍低质量 trial / segment**，从而得到更好的模型。
4. 哪些论文只是**提到现象**，哪些论文已经**深入讨论并提出操作方案**。
5. 对我们下一步“坏 trial 过滤 / gating / reliability-based training”实验，哪些论文最直接有用。

## 总判断

当前这批原文读下来，可以先下四个比较稳的判断：

1. 我们观察到的现象在学术上**内容上已知**，但通常被放在 `within-session nonstationarity`、`trial-to-trial performance variation`、`performance decline over time`、`alertness / attention fluctuation` 这些框架下，而不是被稳定命名为 `round difficulty`。
2. 在我已经读到的原文里，**没有发现一篇几乎同型地直接报告**“多种不同算法在同一批 round 上同步出现 trough，且 round effect 大于 method effect”。
3. 但已经有若干论文非常接近我们的问题，其中最关键的是：
   - **局部时间波动 / 试次级性能波动**：`Grosse-Wentrup 2012`, `Kra08b`, `Nan21`, `Tor20`
   - **坏 trial / segment 识别与剔除**：`Zho16`
   - **trial gating / low-quality trial skipping`：`Grosse-Wentrup 2012`, `Ger16`
4. 对你下一步想做的“剔除普遍低准确率试次再训练”，文献是**有支持的**，但也明确提示两个风险：
   - 提升的往往是**accuracy**，不一定提升 **throughput / real utility**
   - 如果“坏 trial”的定义直接来自测试轮次真实准确率，就很容易形成**标签泄漏或评估泄漏**

## 证据分层总表

| 论文 | 证据层级 | 是否同现象 | 是否有跨方法同步低谷证据 | 是否支持剔除低质量 trial/segment | 深度判断 | 对我们最有用的点 |
|---|---|---|---|---|---|---|
| `Kra08b` | 近直接证据 | 是，较接近 | 否 | 部分支持 | 深入讨论 | 把局部时间变异、offline-online shift、outlier 与 nonstationarity 区分开 |
| `Grosse-Wentrup 2012` | 最接近主轴 | 是，非常接近 | 否 | 是，明确支持 | 深入讨论 | 直接讨论 within-session trial-to-trial performance variation，并做 pre-trial gating / trial rejection |
| `Nan21` | 机制+近直接证据 | 是，但更偏 decline over time | 否 | 否 | 中等深入 | 明确证明 within-session decline，可被外周生理指标预测 |
| `Tor20` | 机制+近直接证据 | 是，但更偏 alertness-driven decline | 否 | 间接支持 | 中等深入 | 用 pre-trial alertness 特征预测 MI performance decline，并建议 adaptation / restore alertness |
| `Ger16` | 近直接证据 | 是，偏 single-trial success fluctuation | 否 | 是，gating | 中等深入 | 直接模拟 gating 低预测 trial，但指出实际 throughput 提升有限 |
| `Zho16` | 直接支持过滤思路 | 不是完全同现象，但高度相关 | 不是 | 是，非常强 | 深入讨论 | 自动识别 bad trials 与 bad segments，并展示少数坏 trial 可跨 transfer 设置反复拖累性能 |
| `Cho18` | 相关方法证据 | 部分相关 | 否 | 否 | 中等 | 关注 trial-to-trial covariate shift 与在线自适应，不直接讨论 shared trough |
| `Sag15` | 运行时异常检测 | 不是核心同现象 | 否 | 部分支持，但对象是电极 | 中等 | 提醒运行时局部性能差也可能来自 electrode reliability 问题 |
| `Thomas 2013` | 评估协议支持 | 不是现象论文 | 否 | 否 | 深入但偏方法学 | 强烈支持 contiguous split / simulated-online / 避免评估假象 |
| `iCSP 2007` | 背景支持 | 大框架相关 | 否 | 否 | 中等 | 早期把 vigilance fluctuation / task involvement 当作 within-session nonstationarity 来源 |
| `Cecotti et al. 2025 review` | 术语与综述支持 | 是，术语层面 | 否 | 间接支持 | 综述 | 明确给出 `within-session variability` 作为术语，并点到 channel/trial selection |

## 逐篇判断

### 1. `Kra08b.pdf`

### 结论

- **同现象程度**：较接近
- **横向多方法共享低谷**：没有直接做
- **是否支持剔除坏 trial**：支持，但作者明确说“outlier removal 不能替代 nonstationarity 分析”
- **定位**：这篇更像是我们现象的上位理论与实验框架来源

### 关键点

- 作者明确把 **online session 内的局部分布变化** 当成研究对象，并在单个在线 session 内计算局部窗口的分布变化与性能变化。
- 他把 trial 作为时间序列的基本采样单位，并强调为了统计独立性，bandpower 窗口不能重叠，`trial` 可以作为时间点样本。
- 他明确展示了：
  - offline 到 online 的分布 shift
  - online session 内部的局部分布漂移
  - performance 在大约 30 分钟内也会出现明显变化
- 他还专门讨论了 `Outliers vs Nonstationarity`，认为删除 outlier trial 可以提升鲁棒性，但**不能把所有问题都解释成 outlier**。

### 和我们问题的关系

- 这篇和我们最像的地方，不在“shared trough across methods”，而在：
  - 它已经把 **局部时间段的性能变化** 当成真实问题；
  - 也已经区分了 **坏 trial** 与 **更广义的非平稳性**。
- 这对你下一步特别重要，因为它提醒我们：
  - “普遍低准确率 trial” 里可能确实有一部分是坏 trial；
  - 但也可能有一部分是更广义的 state drift / local distribution shift；
  - 所以不能简单把所有低谷都当作 artifact。

### 对下一步实验的启发

- 可以做 `bad-trial filtering`
- 但必须同时保留一个判断：
  - 过滤掉的是 `outlier/artifact-driven low-quality trial`
  - 还是 `真正体现 state variation 的 hard segment`

---

### 2. `Grosse-Wentrup_2012_J._Neural_Eng._9_046001.pdf`

### 结论

- **同现象程度**：当前这批里最接近
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：是，明确支持
- **定位**：最适合拿来支撑我们的 paper framing

### 关键点

- 摘要直接说：受试者在一个实验 session 过程中会出现 **large variations in performance**。
- 正文明确写出：
  - `trial-to-trial variations in BCI performance`
  - `Such temporal structures are quite typical for within-session variations in BCI performance`
- 它甚至给了图，显示同一 session 内性能会出现持续一段时间的上升、下降和恢复。
- 作者明确区分了不同时间尺度：
  - 分钟级的 slow drift 更容易预测
  - 秒级快波动更难预测
- 最重要的是，它真的做了：
  - 用 pre-trial gamma power 预测后续 trial performance
  - 根据预测值剔除低预期成功 trial
  - 从而把 group-average accuracy 从 `70.1%` 拉到 `85%`
  - 但代价是要剔除大量 trial

### 和我们问题的关系

- 这篇**没有**做跨算法同步 trough 比较。
- 但它已经非常接近我们现在的核心观察：
  - within-session 的局部性能结构是真实存在的
  - 这些结构不是纯随机噪声
  - 至少一部分 trial 在开始前就带有“更可能成功 / 更可能失败”的状态信息

### 对下一步实验的启发

- 这是做 `trial gating` / `predicted-bad-trial removal` 的最重要参考文献之一。
- 但它也给你一个清楚的 warning：
  - accuracy 可以明显变高
  - 但 throughput / retained-trial ratio 可能变差
- 所以我们后面如果做 trial 过滤，不能只报告 accuracy，还应该至少补：
  - retained trial ratio
  - filtered throughput surrogate
  - 是否对 early-round AULC 真有帮助

---

### 3. `Nan21.pdf`

### 结论

- **同现象程度**：接近，但偏“within-session decline over time”
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：不直接支持
- **定位**：机制证据，说明 within-session decline 是可测、可预测的

### 关键点

- 文章明确研究：
  - `BCI control performance can deteriorate considerably over time`
  - `predict decline in BCI control performance within an ongoing session`
- 设计是连续两段 8.5 分钟 run，在第二段提升任务难度。
- 结果很硬：
  - 第一段不明显变差
  - 第二段性能和 HRV 随时间显著下降
- 作者把它解释为：
  - 注意力 / 认知负荷 / fatigue 相关的 within-session decline

### 和我们问题的关系

- 这篇很适合支持“**同一 session 内局部时间段本身会越来越难**”这一点。
- 但它更像 **coarse temporal drift**，不是我们现在看到的“多个模型在相同 round 反复低谷”的最直接证据。

### 对下一步实验的启发

- 如果后面你要给共同低谷找机制解释，`Nan21` 是很好的 supporting evidence。
- 但它不支持“直接剔除低 trial 就完事”，因为它更强调：
  - 下降是一个可预测的状态过程
  - 适合做 adaptive monitoring，而不只是静态清洗

---

### 4. `Prediction_of_Motor_Imagery_Performance_based_on_Pre-Trial_Spatio-Spectral_Alertness_Features.pdf`

### 结论

- **同现象程度**：接近，偏 alertness-driven performance decline
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：间接支持
- **定位**：把 local performance fluctuation 和 alertness decline 连起来

### 关键点

- 摘要直接说：
  - cognitive state variations, alertness, vigilance 会引起 performance decline
  - 提出一套 protocol 用 pre-trial features 预测 MI performance decline
- 它使用 cumulative MI performance score，把 alertness 当作造成局部性能变化的重要因子。
- 文中还直接建议：
  - 如果 alertness 下降被检测到，可以 **adapt classifier**
  - 或者采取措施恢复 alertness

### 和我们问题的关系

- 它不是在讲 shared trough across methods。
- 但它很适合支撑这样一句话：
  - 我们看到的共同低谷，至少有一部分可能是 **state-driven**，而不是 decoder 独有问题。

### 对下一步实验的启发

- 如果你后面想做“删 trial”以外的版本，这篇支持：
  - `pre-trial risk score`
  - `alertness-aware gating`
  - `state-aware adaptation`

---

### 5. `Ger16.pdf`

### 结论

- **同现象程度**：接近，偏 single-trial success fluctuation
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：是，支持 gating
- **定位**：和 `Gro12` 一起，是最直接的 trial gating 参考

### 关键点

- 文章目标就是找 **single trial predictors for gating**。
- 它明确写：
  - pre-trial mu amplitude / phase 和某些视觉诱发响应与单 trial success 相关
  - 可以考虑用这些特征 **gating trials with low predicted performance**
- 但它也明确给出一个非常重要的负面结果：
  - offline gating simulation 对 device throughput 的提升有限

### 和我们问题的关系

- 这篇支持：
  - trial-level performance fluctuation 不是凭空捏造
  - 某些 trial 在开始前就可能带着“更容易失败”的信号
- 但它不支持：
  - shared trough across methods

### 对下一步实验的启发

- 很适合当我们后面设计 `predict-and-skip` 或 `predict-and-downweight` 的参考。
- 但一定要记住它的 warning：
  - “能预测” 不等于 “在线整体效用一定提升”

---

### 6. `Zho16.pdf`

### 结论

- **同现象程度**：不是完全同一个现象，但和你下一步最相关
- **横向多方法共享低谷**：部分相关，但不是我们要的那种多算法并排
- **是否支持剔除坏 trial/segment**：是，当前最强
- **定位**：如果你下一步要做 trial/segment 过滤，这篇几乎是必读主轴

### 关键点

- 文章目标非常明确：
  - 自动识别 bad trials
  - 用 high-quality trials 优化 ICA spatial filter
  - 再用 accuracy matrix 定位单个 trial 内部的坏 segment
- 它直接报告了一个非常像你现在关心的现象：
  - 某些 trial index（如 `R43`, `R46`）在 self-test 和 session-transfer 中都表现特别差
  - 这些低谷能被追溯到 burst noise / body movement / cable / electrode loosening
- 它还明确指出：
  - 不是所有看起来“不规整”的生理段都会害模型
  - 真正拖垮性能的更常是 burst-like non-physiological artifacts

### 和我们问题的关系

- 这篇最重要的价值不在于“shared trough across methods”本身，
  而在于它已经证明：
  - 少数坏 trial/segment 可以跨多种 transfer 设定持续拖累结果；
  - 这些 bad trial 可以被自动识别与剔除；
  - 位置还可以被定位到 trial 内局部 segment。

### 对下一步实验的启发

- 这是你下一步最值得借鉴的设计之一：
  - 先做 `bad-trial score`
  - 再做 `segment localization`
  - 再比较 `full training` vs `filtered training`
- 但也要注意：
  - 它主要解决的是 `artifact-driven bad trials`
  - 不一定覆盖 `state-driven hard trials`

---

### 7. `Cho18.pdf`

### 结论

- **同现象程度**：部分相关
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：不直接支持
- **定位**：trial-to-trial covariate shift / online adaptive classifier 参考

### 关键点

- 文章明确说 EEG data distribution 会：
  - `trial-to-trial`
  - `session-to-session`
 发生变化。
- 它比较了：
  - `EEG-NAC` 非自适应
  - `EEG-CSAC` 自适应
- 它更关注的是：
  - 何时发生 covariate shift
  - 何时 retrain classifier
  - 自适应相比不自适应能否提高 aggregate accuracy

### 和我们问题的关系

- 它很适合支持“trial-to-trial shift 是已知问题”。
- 但它不是在研究：
  - 哪些具体 round 是共同低谷
  - 哪些 trial 应该删掉

### 对下一步实验的启发

- 如果你后面不只是删 trial，还想做：
  - `detect local shift -> adapt`
 这篇就很有参考价值。

---

### 8. `Sag15.pdf`

### 结论

- **同现象程度**：不是核心同现象
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial/segment**：部分支持，但对象更偏 unreliable electrodes
- **定位**：运行时异常检测与 reliability tracking

### 关键点

- 这篇讨论的是：
  - electrode impedance / displacement / connectivity / artifacts
 造成的运行时 degradation。
- 它明确指出：
  - reliability 检测本身不能直接提升 performance
  - 但检测到异常后，可以：
    - discard unreliable electrodes
    - reweight them
    - trigger adaptation

### 和我们问题的关系

- 它不直接支持 shared trough across methods。
- 但它给了一个非常重要的 operational angle：
  - 局部低谷未必来自 cognitive state；
  - 也可能来自 recording-quality anomaly。

### 对下一步实验的启发

- 你的“删低准确率 trial”实验后面最好补一个 sanity check：
  - 这些 trial 是不是同时伴随明显信号质量异常
  - 否则可能把 state effect 和 artifact effect 混在一起

---

### 9. `Thomas_2013_J._Neural_Eng._10_031001.pdf`

### 结论

- **同现象程度**：不是现象论文
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：不支持
- **定位**：评估协议与 claim 强度控制

### 关键点

- 这篇最有价值的地方是：
  - 推荐使用 contiguous blocks 做 split
  - 这样 test set 才可能反映 fatigue / frustration / inattention / strategy changes
- 它还系统梳理了：
  - offline / online / simulated online 的区别
  - 为什么 simulated online 和真正 online 不能混为一谈

### 和我们问题的关系

- 它支持我们现在所有关于：
  - pseudo-online
  - contiguous split
  - 不要随机打散 trial
的协议选择。

### 对下一步实验的启发

- 如果后面你做 `bad trial filtering`，必须守住：
  - bad-trial score 只能来自可因果获得的信息
  - 不能先看完整在线序列准确率再反推训练剔除

---

### 10. `NIPS-2007-invariant-common-spatial-patterns-alleviating-nonstationarities-in-brain-computer-interfacing-Paper.pdf`

### 结论

- **同现象程度**：大框架相关
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：不支持
- **定位**：早期 nonstationarity/vigilance fluctuation framing

### 关键点

- 早期就已经明确把以下内容当作 BCI nonstationarity 来源：
  - vigilance fluctuations
  - variable task involvement
  - fatigue
- 文章主线是做 invariant CSP，不是研究 local trough。

### 和我们问题的关系

- 它能支持：
  - 我们不该把现象命名得太新；
  - within-session variability 的上位来源早就有人在谈。

---

### 11. `2512.15941v1.pdf`

### 结论

- **同现象程度**：术语与综述支持
- **横向多方法共享低谷**：没有
- **是否支持剔除坏 trial**：间接支持
- **定位**：新综述，适合作为 framing 与术语支撑

### 关键点

- 它明确给出三层 nonstationarity：
  - `within-session variability`
  - `between-session variability`
  - `inter-subject variability`
- 并把 within-session variability 定义为：
  - single session 内由 fatigue / attention fluctuation / emotional state 引起的短时间变化。
- 还明确提到：
  - channel and trial selection strategies

### 和我们问题的关系

- 这篇不能当作“现象最接近证据”。
- 但它非常适合用来支撑术语：
  - `within-session variability`
  - `within-session nonstationarity`

## 哪些论文只是“提到”，哪些已经“深入讨论”

### 只是提到或作为背景

- `iCSP 2007`
- `2512.15941v1`
- `Thomas 2013`

### 讨论了现象，但不深入到可操作 trial 级方案

- `Cho18`
- `Nan21`
- `Tor20`
- `Sag15`

### 已经深入到“怎么处理”

- `Kra08b`
- `Grosse-Wentrup 2012`
- `Ger16`
- `Zho16`

其中最值得单独拎出来的是：

- `Grosse-Wentrup 2012`
  因为它最像我们现在的现象主轴。
- `Zho16`
  因为它最接近你下一步的“剔除低质量 trial / segment 再训练”。

## 对“shared trough across methods”这件事的当前判断

基于目前已经读过的原文，我的判断是：

- **没有看到直接同型证据**：
  即“多种不同算法在同一轮次共同出现 trough”被并排报告。
- **但有两类高相似近证据**：
  1. `Grosse-Wentrup 2012`, `Kra08b`, `Nan21`, `Tor20`
     说明同一 session 内确实存在局部性能结构与时间段波动。
  2. `Zho16`
     说明少数坏 trial 可以在不同 transfer / testing 设置下反复拖累结果。

所以最稳妥的写法仍然是：

> 我们观察到的 shared trough pattern 与文献中已知的 within-session nonstationarity / local performance fluctuation 高度一致，但据目前复核到的原文，还不足以说“跨方法共享 trough”本身已被稳定、直接地单独报道。

## 对“剔除普遍低准确率 trial 才能训练更好模型”的当前判断

### 可以从文献中得到的正向支持

- `Zho16`：强支持，尤其是 artifact-driven bad trials / bad segments
- `Grosse-Wentrup 2012`：支持 pre-trial predicted bad trials 的 rejection
- `Ger16`：支持 gating，但提醒 throughput 提升有限

### 需要特别小心的地方

1. **不要把“低准确率”本身当作训练时可见标签**
   - 如果你根据多种模型在测试轮次上的真实准确率来定义“坏 trial”，再把这些 trial 删掉重训，就很容易把测试信息倒灌回训练流程。

2. **坏 trial 可能不止一种**
   - `artifact-driven`
   - `state-driven`
   - `class-boundary hard trial`
   - `recording-quality anomaly`
   这些不能混成一个桶。

3. **accuracy 提升不等于在线效用提升**
   - `Gro12` 和 `Ger16` 都提醒了这一点。

## 我认为下一步最值得做的实验方向

### 方向 A：训练集 bad-trial 过滤

最接近 `Zho16`。

- 先只在**训练历史库内部**定义 bad-trial score
- 依据可因果获得的特征：
  - trial loss stability
  - pre-trial state features
  - signal quality / variance burst
  - feature-space outlierness
- 比较：
  - full history training
  - filtered history training

### 方向 B：soft gating / downweight，而不是直接删除

最接近 `Gro12 + Ger16`。

- 不是直接删
- 而是：
  - low predicted quality -> lower weight
  - high predicted quality -> higher weight

这条可能比硬删除更稳。

### 方向 C：先分清 artifact-driven 和 state-driven 低谷

最接近 `Kra08b + Zho16 + Sag15 + Tor20` 的组合思路。

- 如果一个 round 被很多方法共同打低，
  先看它更像：
  - bad recording
  - bad state
  - 还是本来就 hard

## 当前最值得继续深读的 3 篇

如果只按“对你下一步实验最有价值”排序，我会排：

1. `Zho16`
2. `Grosse-Wentrup 2012`
3. `Kra08b`

如果按“给 paper framing 最有价值”排序，我会排：

1. `Grosse-Wentrup 2012`
2. `Kra08b`
3. `Nan21` / `Tor20`

## 一句话收束

当前原文复核支持这样一个谨慎但有力的判断：

> 我们看到的现象并不是凭空新造的，它和文献中已知的 within-session nonstationarity、trial-to-trial performance variation、以及 user-state-related local performance fluctuation 高度一致；但“跨方法共享 trough”这一更强的表述，目前更像是我们在严格 pseudo-online 协议下进一步推进出来的经验发现。对于下一步方法设计，文献已经明确支持去探索 bad-trial filtering、pre-trial gating、以及 quality-aware weighting，但也明确提醒这些策略必须避免评估泄漏，并同时衡量 accuracy 与实际在线效用。
