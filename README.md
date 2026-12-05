# Ripple · E2 Cat

基于 OPA1612 的单通道电源纹波测量前端，将低阻抗电源上的微小交流纹波送入示波器。采用 USB-C 5 V 供电，提供 1× / 100× 切换路径，E2 Cat 版本使用板边 SMA 输入和猫形丝印。

![Ripple E2 Cat PCB](docs/images/pcb.png)

## 打开工程

用 **KiCad 10** 打开 [Ripple-E2.kicad_pro](hardware/Ripple-E2/Ripple-E2.kicad_pro)。原理图、PCB 和项目专用符号库位于同一目录；标准符号及封装使用 KiCad 10 官方库。

- [原理图预览](hardware/Ripple-E2/原理图.svg)
- [接线、量程与测量说明](hardware/Ripple-E2/测量说明.md)
- [完整 BOM](hardware/Ripple-E2/assembly/BOM.csv)
- [元件放置坐标](hardware/Ripple-E2/assembly/positions.csv)
- [焊接位号对照及装配图](docs/assembly/README.md)
- [Gerber 制造文件](fabrication/Ripple-E2-Cat-Gerber.zip)

## 设计概况

| 项目 | 内容 |
| --- | --- |
| 主放大器 | OPA1612AID，两级约 10× 放大 |
| 路径选择 | 1× / 100×，两路均有交流耦合及保护网络 |
| 供电 | USB-C，默认 5 V |
| 输入接口 | 左侧板边 SMA，Molex 73251-1153 |
| 输出接口 | 右侧 BNC，连接示波器 1 MΩ 输入 |
| PCB | 72 × 46 mm，四层 FR-4，1.6 mm 板厚 |
| 应用目标 | 可与示波器共地的低阻抗 0～24 V 电源，重点观察 50 Hz～1 MHz 纹波 |

上述输入范围是设计适用范围；本前端共地、非隔离，接线及测量条件详见测量说明。

## 资料版本与验证状态

本仓库以 **2026-11-24 的 Ripple E2 Cat 发布工程**为基础，补入 **2026-12-04 的装配参考资料**。制造 ZIP 保留原始发布文件；其校验值见 [来源清单](docs/source-files.json)。原理图和 PCB 与该发布工程一致。

项目中保留原始 ERC / DRC 报告。仓库整理时的重新检查记录见 [验证记录](docs/validation.md)。检查按项目已有规则运行，报告中列出了被忽略的检查项。

[板级仿真报告](hardware/Ripple-E2/板级仿真.html)及 [SPICE 复跑说明](hardware/Ripple-E2/simulation/README.md)记录了模型假设和仿真结果。仿真增益约 99.34×（1 kHz），带内输入等效噪声约 2.97 µV RMS（50 Hz～1 MHz）；这些是模型结果。仓库尚未收录完整的实物增益、噪声及温漂验收报告，实际性能需要结合供电、屏蔽、接地、源阻抗和示波器验证。

TI 的 OPA161x 宏模型由使用者按复跑说明另行下载，未随仓库分发。

## 目录

```text
hardware/Ripple-E2/   KiCad 源文件、BOM、坐标、原始检查和仿真资料
fabrication/         原始 Gerber ZIP 及展开的制造文件
docs/assembly/       焊接工作簿、全板位号图、PDF 和局部定位图
docs/images/         PCB 预览
docs/source-files.json  原始文件大小与 SHA-256
docs/validation.md   本次仓库整理的验证记录
```
