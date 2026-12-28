[English](README.md)　/　**简体中文**　·　[论文初稿](paper/README.zh-CN.md)　·　[中文 Word](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_CN.docx)　·　[英文 Word](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Draft_EN.docx)　·　[补充方法 HTML](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/paper/VTouch_Supplement.html)

# VTouch · 单内镜重建柔性触觉指的三维大形变

**一个内部相机，持续输出外套上 3,649 个材料顶点的三维位移。** 左侧是内镜预览，中间是预测表面，右侧是用于核对的实拍。模型接收内镜空载参考和后续图像提取的特征，无需输入触点所在区域、触头指令、角度或外部画面。

![内镜输入、三维预测与多视角实拍同步回放](figures/hero.gif)

**GS162 · 倾角留出 75°**　动作 156 的全部 42 个同步时刻。虚线标出空载轮廓，颜色表示法向内移。按记录时钟播放，保留一次 0.6 s 采样间隔。曲线读数为预测量，单位是模型毫米。见 [样例复算](model/README.md)。

[实验下载与演示](https://github.com/googo2025/VTouch-Large-Deformation/releases/tag/v1.0.0)　[研究历程](archive/HISTORY.md)　[270 条核查记录](evidence/all_audits.csv)　[分组留出](evidence/protocols.csv)

## 形变幅度有多大

在有局部三维教师的 **11 条圆柱录像** 中，教师估计的逐录像峰值内移为 **9.68–11.58 模型毫米**，达到空载半径的 **55.3%–66.2%**。整段录像留出时，内镜与教师在同一有效区分别取峰值，平均绝对差为 **0.466 模型毫米**。固定到教师峰值的帧和材料点后，平均内移差为 0.704 模型毫米。

528 条圆柱录像的名义行程覆盖 0–25 mm，上述 11 条均为 15 mm。沿空载法向的内移包含局部凹陷和整指弯曲。达到半径一半的区域分布在 384/1,625 个动态时刻，只占 2,438/816,083 个有效顶点次。[逐录像峰值](evidence/strata/peaks_by_video.csv) · [按幅度分层的误差](evidence/strata/strata_summary.csv)

## 强泛化测试视频 · 白手套的七段自由触压

[![预测网格叠加到侧视实拍，展示单指按压、圆顶斜压、轴向按入、压弯、滑动、上下对捏和多指包握](figures/white-glove-actions.gif)](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/figures/white-glove-actions.mp4)

**[下载高清 MP4 · 20.11 秒](https://github.com/googo2025/VTouch-Large-Deformation/raw/refs/heads/main/figures/white-glove-actions.mp4)**　·　[逐帧时间、原帧编号和预测峰值](evidence/white-glove-action-frames.csv)　·　[全片 1,087 帧核查](evidence/white-glove-evaluation.csv)

**右侧实拍上的青色线网，来自中央同一张 3,649 顶点预测网格。** 左上是内镜输入，左下是预测圆头的另一视角。可以从 11.01 秒看压痕两次滑向根部，再从 14.72 秒对比上下对捏时两侧的形变。

侧视只供核查。画面已补偿夹座运动，网格按固定相机参数近似投影。遇到白手套等亮区，改用橙色点线标出预测外轮廓，便于看清手指和投影偏差。下方曲线显示预测峰值内移，单位为模型毫米。七段之间直接切换，每段保留原始采样间隔，计时精确到 0.01 秒。

| 视频起点 | 动作 | 原内镜帧（从 0 计） |
|---:|---|---:|
| 0.00 s | 单指沿指身按压三次 | 514–542 |
| 3.30 s | 圆顶斜压 | 556–575 |
| 5.70 s | 沿指轴按入圆顶 | 582–606 |
| 8.61 s | 从上方大幅压弯 | 622–640 |
| 11.01 s | 从圆头向根部长距离滑动两次 | 723–755 |
| 14.72 s | 上下对捏两次 | 789–810 |
| 17.01 s | 多指包握、弯曲与释放 | 966–992 |

**GS162 · record0**　从一条未参与本轮训练和选模的手动录像中选取 175 帧。对捏时模型有形变响应，但两侧凹陷还原不对称。手指遮挡时，实拍无法核验被遮住的接触位置和压深。全片标注的单指、对捏和包握帧上，侧视可见边缘位移误差分别为 3.29、15.37 和 13.26 px，按有效测线点次加权。[单指短版](figures/white-glove.gif) · [短版逐帧记录](evidence/white-glove-frames.csv)

## 试验台与加载方向

![双轴调姿工装与 E02 半球触头的 CAD 装配示意](figures/rig.png)

A 控制试件的周向角，B 控制指轴的倾角。E02 触头沿机器竖直方向加载，球头半径 2.5 mm。右图省略了夹具，展示 A 0°、B 60° 的侧向投影。图中间距仅供示意。内镜沿空腔观察内芯纹路，上方双目和侧视记录外套运动，外部相机不参与部署推理。

空心纹理内芯采用 Shore A 40 硅胶，黑色外套采用 Shore A 0 硅胶，后部手工拉伸粘接。内镜为直径 3.5 mm 的 N735 模组，搭载 OV9734 图像传感器，使用标称 140° 的“无畸变”镜头。实装视场与残余畸变未独立测定。内镜和侧视相机均记录 1280 × 720 图像，上方 OAK-D-S2-FF 记录双目灰度图。详见[论文第 2.1 节](paper/README.zh-CN.md#hardware)。

## 从外部多视角得到哪些监督

![双目和侧视对照的局部教师，T28](figures/teacher.gif)

**T28 · 外部重建**　15 个实际采样时刻。左右目约束表面可见部分的三维材料运动，侧视补充下缘与单视角材料点的二维投影。外套上的点跨帧绑定在同一三角面上。图中轮廓随可见性重新计算，触头遮挡处不补成实测。左下角曲线表示最大总位移。这个历史教师示例展示了标签如何产生。

## 同一材料网格如何随按压运动

![圆柱按压，内镜与侧视实拍](figures/cylinder.gif)

**B12 · 圆柱按压**　20 个精选时刻。这里展示较早的 GS141，右下角把预测结果叠回独立侧视图。曲线表示最大法向内移，与上图的总位移定义不同。不同录像的视角、色标和动作均有差异，不宜凭这些动画比较版本精度。

## 训练与推理如何衔接

1. **建立教师。** 以空载外套为材料坐标，按时钟和动作配对。圆柱组先用上一帧初始化，每个活动帧做 4 次几何更新，再将全段活动帧联立，进行 5 轮迭代重加权的稀疏 Gauss–Newton 求解。网格附着高斯提供双目灰度残差。11 条录像中有 10 条另行修正压痕肩部。可靠的双目点提供三维运动，单视角提供二维监督，触头遮挡处保留缺失。[观测覆盖](evidence/coverage.json) · [教师流程矢量图](figures/teacher_flow.svg)

![从外部相机生成训练监督和留出观测](figures/teacher_flow.png)

2. **仅用内镜恢复网格。** 当前图像与压前图像给出纹路位移，跨阈值插值得到的两项初压统计量进入共享编码器。首次达到阈值的实际帧还参与轴向和周向两个位置参数的融合。一个共享网络预测 32 个参数，解码到固定拓扑。读者可以在 [field.py](model/field.py) 查看坐标变换和位移公式。[推理流程矢量图](figures/model_flow.svg)

![由内镜估计共享形变参数并计算完整网格](figures/model_flow.png)

3. **分开训练与回测。** 按整段录像、工位、周向角或倾角划分训练和测试。工位划分有部分动作来自同一长录像，训练和测试帧段无重叠。不同划分复用同一实验平台，均为开发期回测。[分折核查](evidence/fold_audit.csv) · [训练流程矢量图](figures/fold_flow.svg)

![分折训练、冻结模型及留出动作评分](figures/fold_flow.png)

## 复算一个完整动作

在安装了 NumPy 和 CPU 版 PyTorch 的环境里，从仓库根目录运行

```bash
python -B model/replay.py
```

示例从 42 × 448 的已提取内镜特征开始，解码为 42 × 3,649 × 3 的位移数组，再读入回放存档进行比较。附有倾角折和三个整录像折的数值权重、模板及来源摘要。复现成功说明计算与存档吻合。设备精度须另用外部测量评价。

## 原始记录和统计

| 下载内容 | 范围 | 核查入口 |
|---|---|---|
| [精选交互演示](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_selected.zip) | 27 个同帧模型选项、半球、圆柱、白手套及早期教师，200 张历史表 | [解压并运行](archive/demo_README.md) |
| [圆柱数值记录](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_body_raw_528.zip) | 14 个计划，528 条录像索引，76,328 个内镜时间戳 | [范围](archive/BODY_README.md)和[逐条索引](archive/BODY_INDEX.csv) |
| [半球数值记录](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_raw_cap.zip) | 425 个计划动作，387 个入组，240 个纳入常规压入评分 | [纳入与排除](archive/CAP_README.md) |
| [统一参考复核表](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/VTouch_statistics.zip) | 逐点及逐录像结果、参考系、消融与结构对照 | [同点比较](evidence/triplets.csv)和[参考修正](evidence/replay.csv) |
| [方法与代码](https://github.com/googo2025/VTouch-Large-Deformation/releases/download/v1.0.0/history.zip)及八卷历史表 | 408 个文档、3,554 个代码条目、3,116 份 CSV、568 份 JSON | [来源索引](archive/HISTORY_INDEX.csv)和[文件校验](archive/HISTORY_CHECKS.json) |

数值包保留帧编号、时间戳、标定和实验关联，部分文件按列提取或去除设备标识。原视频只提供精选回放，原始设备指令、凭据及封存试次未收录。旧方法按当时的统计口径保存。复用的基线和不同随机初始化不构成独立样本。

## 如何解释精度

同一时刻、同一材料点上，三维位移差按向量相减后取欧氏长度，再按点次平均。下表采用整段录像留出。单位为模型毫米。

| 测量位置 | 点次 | 教师对双目 | 内镜对双目 | 内镜对教师 |
|---|---:|---:|---:|---:|
| 圆柱组两个留出标记 | 2,565 | 0.726 | 0.754 | 0.147 |
| 半球按压组所有共同标记 | 15,603 | 0.250 | 0.316 | 0.283 |
| 上行中落在半球表面的部分 | 181 | 0.343 | 0.429 | 0.435 |

半球表面共同点来自两条录像，集中在交界附近。冠顶最后 5 模型毫米缺少直接三维漆点。双目观测受三角化、时序和配准影响，完整输出与独立测量覆盖必须分开。B60° 只在夹座位姿可靠时做动态修正，B45°、B75° 保留原参考。白手套用于自由手势回放，不参与主表训练和选模。

## 连续按压与逐录像差异

![连续三次按压的逐帧局部峰值及11条录像峰值差](figures/peak_trace.png)

左图取 11 条圆柱录像按全段峰值绝对差排序的中位录像（1272）。两条曲线分别取各帧共同有效区域内的最大法向内移，缺测处断开。右图对每条录像分别取两条曲线各自的最大值再计算绝对差。单位为模型毫米。这里只比较有教师覆盖的位置。

[逐帧数据](evidence/strata/peaks_by_frame.csv) · [逐录像数据](evidence/strata/peaks_by_video.csv) · [矢量图](figures/peak_trace.svg) · [绘图脚本](diagram.py)（使用 NumPy、Pandas、Pillow 及微软雅黑字体）
