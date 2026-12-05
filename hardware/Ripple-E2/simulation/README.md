# 复跑 E2 仿真
使用 Python 3 和 ngspice 47。先从 [TI 的 OPA161x PSpice 模型包](https://www.ti.com/lit/zip/sbom396) 解压 OPA161x.LIB 到本目录，保持文件名大小写。此次模型版本为 Final 1.5，模型文件 SHA-256 为 c86df5d4b2d26ec196c0a6158a61004a6747aec5440fcc2031674ad62a448ef7。

在此目录运行 `python3 simulate.py`。当前目录中的 .spiceinit 会选择 PSpice 兼容模式。脚本重建 runs/，输出 gain_sweep.csv 与 results.json。reference_runs/ 包含发布时用过的网表和日志；独立运行其中的网表时，从当前目录启动 ngspice 并先创建 runs/。lengths.json 的单位为 mm，记录外层各网络的走线总长。

前端网络与 PCB 元件对应。网表中 Rps1/Rps2 对应 R107/R112，R1/R2 对应 R101/R102，R4/R5 与 R4b/R5b 对应两级 1.8 kΩ/200 Ω，C113/C114 是装配的 18 pF 补偿电容。OPA161x 宏模型每路调用一次。输入的 J1–C101 与 C101–R101 两段走线采用实际长度，估算单位电感 0.55 nH/mm，单位电容标称 0.15 pF/mm。开关断开触点、线缆电容及电路板单位长度对地电容是假设值，可在仿真脚本中修改。USB 负载开关用稳态导通电阻等效，仿真不覆盖上电、插拔或 24 V 阶跃。
