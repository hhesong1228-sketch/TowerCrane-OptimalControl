# 加入后端平衡重后的二维塔吊模型

本次在现行连续体塔身—起重臂 + ALE-ANCF 吊索模型上加入后方柔性平衡臂及其末端固定配重。以下是基于原运动学的能量推导，不是实机参数辨识。原模型的塔身、前臂柔性及绳索自由度保留。

## 几何与假设

坐标仍为 X 向右、Y 向下，原点位于未变形塔顶。塔身模态坐标为 η，塔顶位移和转角分别为 aη、bη，其中 a=φ(H)，b=φ′(H)。前臂仍采用 Y=ξbη+ψ(ξ)ζ。

后方平衡臂长度 Bc，线密度 μc，弯曲刚度 EI_c，末端配重质量 mc。平衡臂与塔顶刚接，采用与前臂相同的 Euler–Bernoulli 梁假设模态法；配重视作固连在梁端的集中质量，无摆动自由度。由塔顶向后量取 s∈[0,Bc]：

\[
r_c(s)=\begin{bmatrix}-s+a\eta\\-s b\eta+\chi(s)\rho\end{bmatrix},\qquad
\dot r_c(s)=\begin{bmatrix}a\dot\eta\\-s b\dot\eta+\chi(s)\dot\rho\end{bmatrix}.
\]

后臂端竖向位移的负号来自几何位置，不能直接把前臂的正力臂用于配重。

## 能量与新增矩阵

后臂模态坐标为 ρ，模态形函数 χ(s) 与前臂一样满足根部零位移、零斜率。后臂弯曲刚度为 EI_c。配重质心取在梁端 Bc，忽略配重块自身转动惯量。

定义后臂任一点的位移雅可比：

\[
J_c(s)=\begin{bmatrix}a&0\\-s b&\chi(s)\end{bmatrix},
\qquad J_c^*=J_c(B_c).
\]

列顺序为 (η,ρ)，嵌入完整广义坐标时其他列为零。后臂与配重的动能、弹性能及重力势能为

\[
T_c=\tfrac12\mu_c\int_0^{B_c}\|J_c(s)[\dot\eta;\dot\rho]\|^2\,ds
+\tfrac12m_c\|J_c^*[\dot\eta;\dot\rho]\|^2,
\]

\[
V_c=\tfrac12 EI_c\int_0^{B_c}(\chi''(s)\rho)^2\,ds
- g\left[\mu_c\int_0^{B_c}y_c(s)\,ds+m_c y_c(B_c)\right].
\]

因此新增结构质量矩阵、刚度矩阵和广义重力载荷：

\[
\Delta M=\mu_c\int_0^{B_c}J_c(s)^TJ_c(s)\,ds+m_c(J_c^*)^TJ_c^*,
\]

\[
\Delta K_{\rho\rho}=EI_c\int_0^{B_c}\chi''(s)^T\chi''(s)\,ds,
\quad
\Delta F_g=g\left[\mu_c\int_0^{B_c}J_{c,y}(s)^T\,ds+m_cJ_{c,y}(B_c)^T\right].
\]

这包含塔身与后臂模态的惯性耦合。后臂端的重力矩在塔身坐标上为负，梁本身的重力使后臂向下弯曲。配重通过梁端位移参与动能、重力和静态挠度，但不增加独立配重自由度。完整模型沿用原吊索约束系统，只扩展结构坐标块。

## 静态平衡及参数选择

当前默认参数已切换为工程尺度：塔高 40 m、前臂 58 m、后臂 15 m、吊绳 30→10 m，配重 12000 kg，仿真 60 s。来源、假设及质量/刚度见 [MATLAB 运行指南](../../matlab/README.md)。下文的小尺寸数值与 10 s 验证结果保留为历史案例，不代表当前默认参数。

令后部一阶质量矩 S_r=m_c B_c+μ_c B_c²/2。吊索竖直、固定小车位置 x 时，塔顶所受静态净力矩（使前臂向下为正）为

\[
\mathcal M=g\left[\frac{\mu_J B^2}{2}+(m_T+m_P+\rho_A L)x-S_r\right].
\]

某一指定工况下的零净力矩配重为

\[
m_c^*=\frac{\mu_JB^2/2+(m_T+m_P+\rho_A L)x-\mu_cB_c^2/2}{B_c}.
\]

这只平衡一个静态工况，不消除前臂自身弯曲，也不意味着移动小车、变绳长或摆动过程中始终平衡。若计算得到负质量，说明该工况不适合按给定后臂参数实现零力矩。

历史实验室尺度演示参数 Bc=1.5 m、μc=8 kg/m、EI_c=3×10⁴ N·m²、mc=50 kg，均未标定。原初始工况 x=2 m、L=2 m 时，零力矩配重为 51.6 kg；50 kg 示例留有 23.544 N·m 正向净力矩（无后部质量时为 847.584 N·m）。动态响应和频率还受新增惯性影响，不能由静态力矩比例直接推断。

## 运行

```matlab
addpath('matlab'); setup_paths;
test_counterweight;
out = tower_crane_counterweight;
```

运行成功后，输出保存在 `report/counterweight/`，包含 MAT、时程 CSV、响应图和包含后臂/配重的几何图。两个仿真入口都启用两阶后臂模态与非零质量；`continuum.parameters()` 保留无后臂的历史基准参数供旧验证脚本复现。

自定义参数：

```matlab
p=continuum.counterweight_parameters();
p.counterweightMass=12000;       % kg，末端点质量
p.counterjibLength=15;       % m，塔顶至配重质心的水平力臂
p.counterjibDensity=150;        % kg/m，柔性平衡臂均布质量
p.EICounterjib=2e9;         % N·m²，后臂弯曲刚度
p.nRear=2;                 % 后臂保留模态数
out=continuum.simulate(p);
```

## 验证与边界

`test_counterweight` 检查后臂自重及端点荷载下的独立悬臂梁解析静挠度、塔身与后臂惯性耦合、完整耦合静平衡、质量正定性、约束独立性及无阻尼固定域能量守恒。独立静挠度采用 16 阶后臂模态，允许 2% 截断误差。

本模型仍为二维小转角模型：不包含后臂剪切变形、配重块自身转动惯量、塔身轴向缩短、轴力几何刚度/P–Δ效应、三维回转或基础倾覆。新增重量会增加实际轴向载荷，但当前横向线性梁模型没有对应的轴向自由度和稳定性方程。后臂振动仅在保留的模态内表示；研究高频响应需做模态收敛检查，研究整体屈曲需引入轴力和几何刚度。历史报告和已生成的旧 PDF 不代表本次有配重模型。

### 本次执行记录

独立 Python 数值核对：16 阶后臂模态在端点配重与均布自重作用下的端点挠度为 0.020049003 m，解析解为 0.020049188 m，相对误差约 9.2×10⁻⁶。2026-12-06 在沙箱外成功运行 MATLAB：后臂解析静挠度、惯性耦合、静平衡和能量守恒测试通过，固定域测试能量漂移 9.507×10⁻¹² J。完成 10 s 新模型仿真，最大位置约束误差 2.865×10⁻¹² m。此前 neon 启动错误出现在沙箱环境中。

结果位于 `report/counterweight/`；二维视频及预览位于 `presentation/animation/counterweight/`。动画由 `scripts/animate_counterweight.py` 根据新 MAT 状态生成，主图位移比例为 1，插图相对初始构形的结构振动放大 10 倍。
