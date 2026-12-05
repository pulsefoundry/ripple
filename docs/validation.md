# 仓库整理验证记录

日期：2026-12-05。工具：KiCad CLI 10.0.5。

## 设计文件

硬件目录来自 `Ripple-E2-Cat-KiCad.zip`。复制完成后逐文件校验发布包中的所有文件，确认内容一致；仓库整理未修改原理图和 PCB。

`fabrication/Ripple-E2-Cat-Gerber.zip` 保留原始制造包，展开版本位于 `fabrication/gerber/`。源文件名称、大小和 SHA-256 记录在 [source-files.json](source-files.json)。两个原始 ZIP 的完整性检查均通过。

## 本次重新检查

在 `hardware/Ripple-E2/` 目录执行：

```sh
kicad-cli sch erc --exit-code-violations --format report \
  --output ../../docs/repository-erc.txt Ripple-E2.kicad_sch
kicad-cli pcb drc --exit-code-violations --schematic-parity --format report \
  --output ../../docs/repository-drc.txt Ripple-E2.kicad_pcb
```

| 检查 | 结果 |
| --- | --- |
| ERC | 0 错误，0 警告 |
| DRC | 0 违规 |
| 未连接项 | 0 |
| 原理图一致性 | 0 问题 |
| 封装检查 | 0 错误 |

报告：[ERC](repository-erc.txt) · [DRC](repository-drc.txt)。项目沿用原有检查规则及忽略项，完整忽略项见报告。运行过程中出现本机 Fontconfig 配置警告，两个 KiCad 检查进程均正常退出。

## 验证范围

本次确认源文件完整性、文档链接和 EDA 检查结果。原有仿真结果、模型假设及复跑说明一并保留，本次未重新运行 SPICE，也未进行实物性能测试。装配参考图不等同于硬件验收记录。
