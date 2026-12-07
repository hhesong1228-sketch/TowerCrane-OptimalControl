# MATLAB 模型与运行指南

更新日期：2026-12-06。当前模型为 **柔性塔身＋柔性前臂＋柔性后臂＋后臂端部集中配重＋ALE-ANCF 吊索及吊物**。

日常使用桌面主文件夹：`/Users/hesong/Desktop/TowerCrane-OptimalControl`。

## 1. 运行当前模型

在 MATLAB 命令窗口执行：

```matlab
cd('/Users/hesong/Desktop/TowerCrane-OptimalControl');
addpath('matlab');
setup_paths;
out = tower_crane_counterweight;
```

该入口完成 60 秒仿真并保存数据和图片。塔身、前臂、后臂均采用 Euler–Bernoulli 柔性梁假设模态法，默认各保留两阶；吊索默认采用三个 ALE-ANCF 单元。后臂根部与塔顶刚接，12000 kg 配重固定在后臂末端，随梁端变形运动。

`setup_paths` 只添加当前项目的 `matlab`、`tests` 和 `analysis`，不会加载报告里的历史代码快照。每次新开 MATLAB 会话执行一次即可。

## 2. 查看仿真结果和二维视频

MP4/GIF 和视频预览使用当前工程尺度的 60 秒仿真数据生成，主画面按真实比例显示。

以下链接相对于这份 README，均指向桌面主文件夹中的文件。

| 文件 | 内容 |
| --- | --- |
| [simulation.mat](../report/counterweight/simulation.mat) | 参数、时间、全部状态、约束和动力学输出 |
| [history.csv](../report/counterweight/history.csv) | 塔顶水平位移、前臂端和后臂端竖向位移、吊物摆角、约束误差 |
| [simulation.png](../report/counterweight/simulation.png) | 位移、摆角、索力等时程 |
| [geometry.png](../report/counterweight/geometry.png) | 含柔性后臂和配重的五个时刻构形 |
| [二维视频 MP4](../presentation/animation/counterweight/hoist_20m_30s/tower_crane_simulation.mp4) | 1600×900、30 帧/秒，20 秒（3 倍速，完整 60 秒仿真） |
| [GIF 动画](../presentation/animation/counterweight/hoist_20m_30s/tower_crane_simulation.gif) | 同一工况的动画预览 |
| [视频预览图](../presentation/animation/counterweight/hoist_20m_30s/preview.png) | 视频中间时刻的画面 |
| [视频数据来源记录](../presentation/animation/counterweight/hoist_20m_30s/metadata.json) | MAT 文件路径及校验值、帧率、约束误差和显示倍率 |

视频主画面显示真实比例；右上角显示相对初始静平衡构形的结构振动，放大 10 倍。初始构形已经包含重力造成的静态弯曲。塔身看起来接近直线不代表按刚体建模。

MATLAB 仿真会更新 MAT、CSV 和 PNG；**MP4/GIF 需要在仿真完成后单独重新生成**，不会随 MATLAB 运行自动更新。

## 3. 修改参数

当前有配重模型的参数入口是 [counterweight_parameters.m](+continuum/counterweight_parameters.m)。它先读取基础参数，再启用柔性后臂与配重。

| 参数 | 当前示例值 | 含义 |
| --- | --- | --- |
| `counterweightMass` | 12000 kg | 后臂末端集中质量 |
| `counterjibLength` | 15 m | 后臂长度 |
| `counterjibDensity` | 150 kg/m | 后臂均布线密度 |
| `EICounterjib` | 2×10⁹ N·m² | 后臂弯曲刚度 |
| `nRear` | 2 | 后臂保留模态数 |
| `nTower`、`nJib` | 各 2 | 塔身、前臂保留模态数 |
| `nElem` | 3 | 吊索单元数 |
| `tEnd` | 60 s | 仿真时长 |

当前采用工程尺度示例：塔高 `H=40 m`、前臂 `B=58 m`、后臂 `15 m`，吊绳 `30→10 m`，小车位置 `20→35 m`。前臂长度以 [Liebherr 125 EC-B 6 官方规格](https://www.liebherr.com/en-int/p/297236-8470744) 的最大工作幅度 58 m 为尺度参考；工作幅度在这里近似为梁长。塔高不是厂家额定吊钩高度，其余参数均为建模假设。

吊物 1000 kg、小车 500 kg、配重 12000 kg；塔身/前臂/后臂线密度分别为 250/100/150 kg/m，等效弯曲刚度分别为 1×10¹⁰/2×10⁹/2×10⁹ N·m²。等效单根吊索线密度 1.5 kg/m，`EA=1.2e7 N`、`EI=1 N·m²`，不包含实际滑轮倍率。质量和刚度随尺寸一起调整，未经过实机标定。

小车在 5–35 s 内移动，收绳在 10–40 s 内进行，五次曲线峰值速度分别为 0.9375 m/s、1.25 m/s；总仿真 60 s、输出 1201 点。若要用修改后的参数重新生成上述全部文件，可修改参数文件后再次运行 `tower_crane_counterweight`，随后按第 4 节生成视频。

只做自定义计算、暂不导出文件时：

```matlab
p = continuum.counterweight_parameters();
p.counterweightMass = 12000;
p.counterjibLength = 15;
p.EICounterjib = 2e9;
p.nRear = 2;
out = continuum.simulate(p);
```

`continuum.simulate(p)` 返回计算结果，不会自动写出文件。`out.rearTipY` 为后臂端点相对未变形塔顶的竖向坐标，向下为正，包含塔顶转角和后臂弯曲的共同贡献。

注意：`continuum.parameters()` 仍返回**无后臂的历史基准参数**，用于复现旧分析。计算当前新模型时请使用 `continuum.counterweight_parameters()`。

## 4. 重新生成二维视频

先在 MATLAB 中运行第 1 节，生成 `report/counterweight/simulation.mat`。然后在系统终端执行：

```bash
cd /Users/hesong/Desktop/TowerCrane-OptimalControl
python3 -m venv .venv-video
.venv-video/bin/python -m pip install numpy scipy matplotlib pillow imageio imageio-ffmpeg
.venv-video/bin/python scripts/animate_counterweight.py --speed 3 --output-dir presentation/animation/counterweight/hoist_20m_30s
```

首次需要创建环境并安装依赖，之后只需执行最后一行。视频写入 `presentation/animation/counterweight/hoist_20m_30s/`。脚本读取新模型 MAT 状态，并核对塔顶、前臂端、后臂端、吊点和吊物端点几何。

动画脚本从 MAT 参数读取塔高、前后臂长、配重及总时长，自动调整画面范围和帧数。上述命令输出 MP4 为 30 帧/秒、3 倍速播放；GIF 为 640×360、5 帧/秒，同样覆盖完整仿真时程。省略 `--speed 3` 则按实时速度播放。

## 5. 新模型验证

初始化 MATLAB 路径后执行：

```matlab
test_counterweight;
```

检查包括：后臂自重和端部集中荷载下的解析静挠度、塔身与后臂惯性耦合、完整耦合静平衡、质量矩阵正定性、约束独立性，以及无阻尼固定绳长工况的能量守恒。静挠度测试使用 16 阶后臂模态，默认动态仿真使用两阶；二者精度结论不能直接互换。

旧实验室尺度（4 m 塔身、3 m 前臂、50 kg 配重）的 2026-12-06 执行结果：该测试通过，固定域能量漂移约为 `9.507e-12 J`；新模型完整 10 秒仿真的最大位置约束误差约为 `2.865e-12 m`。这些检查不等同于动态模态收敛或实机精度验证。

此前 MATLAB 在沙箱中出现 `neon` 处理器检测错误；已在沙箱外成功完成本次测试与仿真。

此前收绳 6 m 的工程尺度工况已完成 60 s 仿真：最大位置约束误差 `4.391e-12 m`，全部状态有限、采样最小吊索张力为正；MAT、CSV、响应图和几何图已更新。此检查不替代模态/网格收敛与实机标定。

当前 30 秒收绳 20 m（30→10 m）工况已完成 60 s 仿真：最小采样吊索张力 9639.64 N、最大绝对摆角 3.966°、最大位置约束误差 4.391e-12 m，全部状态有限。数值记录见 `report/counterweight/validation.json`。

## 6. 目录和其他入口

```text
matlab/
├── README.md
├── setup_paths.m
├── tower_crane_counterweight.m       当前模型；输出 report/counterweight/
├── tower_crane_continuum_ancf.m       同一有配重模型；输出 report/continuum/
├── tower_crane_aleancf.m              集总支撑＋ALE-ANCF 吊索
├── tower_crane_flexible_variable_length.m  简化柔性变绳长模型
├── tower_crane_dae_simulation.m       最初的固定绳长 DAE 演示脚本
├── +continuum/                       塔身、前后臂及配重耦合实现
├── +aleancf/                         ALE-ANCF 吊索实现
├── +flexcrane/                       简化模型及共用输入
├── +singlepend/                      单摆对照模型
├── tests/                           测试
└── analysis/                        分析与对照脚本
```

`+` 开头的目录是 MATLAB 包，保持现有层级即可。除 `tower_crane_dae_simulation` 为脚本外，上述仿真入口均为函数。

`tower_crane_continuum_ancf` 也已启用有配重参数，但视频脚本读取的是 `report/counterweight/simulation.mat`，因此生成新视频时统一使用第 1 节入口。

## 7. 历史基准验证与对照

以下脚本仍主要使用 `continuum.parameters()` 的无后臂基准，现有结果不能作为有配重新模型的动态收敛结果。

| 命令 | 用途及输出 |
| --- | --- |
| `test_flexible_variable_length` | 简化柔性变绳长模型测试 |
| `test_aleancf` | ALE-ANCF 绳索测试 |
| `test_continuum_ancf` | 无后臂连续体基准回归，内部调用连接符号审计 |
| `test_continuum_high_modes` | 梁模态归一化与正交性检查 |
| `audit_continuum_connection` | 塔身与前臂刚接符号检查 |
| `validate_continuum_structure` | 无后臂基准的静挠度核对、动态模态加密 |
| `plot_continuum_static_validation` | 绘制上述已生成结果 |
| `analyze_continuum_modal_convergence` | 无后臂基准的三阶、四阶模态对照 |
| `summarize_continuum_sign_fix` | 修正前后历史结果汇总，需要已有数据 |
| `test_rigid_continuum`、`compare_rigid_flexible` | 无后臂模型刚柔对照；输出 `report/rigid_flexible/` |
| `test_singlepend`、`compare_singlepend_aleancf` | 单摆与 ALE-ANCF 对照；输出 `report/singlepend_aleancf/` |
| `analyze_fast_hoist`、`check_fast_hoist_resolution`、`summarize_fast_hoist` | 快速收绳分析；输出 `report/fast_hoist/` |

快速收绳汇总依赖已有的 `report/singlepend_aleancf/comparison.mat`。历史无后臂刚性模型通过 `nTower=nJib=0` 去除弹性自由度；新模型还包含 `nRear`，不能只清零前两者便称为全刚性结构。

## 8. 建模推导

见 [柔性后臂与末端集中配重建模说明](../report/continuum/counterweight_model_zh.md)，包含运动学、质量与刚度矩阵、重力项、参数和适用范围。旧双语说明书和 PDF 记录原基准模型；新增后臂与配重部分以这份更新说明为准。
