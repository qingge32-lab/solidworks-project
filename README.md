# SolidWorks Project · 机械设计与复核

把原生装配联动、图纸和计算书的复核流程整理成 Codex 技能，并附一个可独立运行的齿轮转角检查器。独立社区项目，与 Dassault Systèmes 无隶属关系。

## 先跑一个往返算例

在仓库根目录使用 Python 3.10 或更新版本。检查器仅用标准库，无需安装 SolidWorks。

```sh
python skills/solidworks-project/scripts/check_gears.py examples/angles.csv 80 20 --mesh external --tol-deg 0.001 --json
```

预期结果为 `status=pass`、9 个采样点、角位移比 −4、最大误差 0°。示例包含跨越 ±180° 及回程。把第二个数据点的 −60 改为 +60 可复现反向错误。

|输入或输出|含义|
|---|---|
|`driver_deg,driven_deg`|UTF-8 CSV 表头。以第一组角度为初始姿态，两轴同向观察，逆时针为正|
|`80 20`|主动、从动齿数。扇形轮用母轮齿数|
|`external / internal`|外啮合反向，内啮合同向|
|`--tol-deg`|相对起点的累计输出角绝对误差上限，单位为度|
|`first_failure_row`|首个超差行，含表头计数。通过时为空|
|`row / expected_deg / actual_deg`|最大误差所在行及对应的理论、实际累计输出角|
|退出码|0 通过，1 超差，2 参数或数据无效|

每步两轮实际转角及理论转角均须小于 180°。记录须按运动时间排序。采样间漏掉整圈无法从角度序列辨认。仅适用于定轴单级圆柱齿轮。检查结果不能证明无干涉、齿形正确或仪表达到精度等级。

## 在 Codex 中使用

把 [技能目录](skills/solidworks-project) 整个复制到 `~/.codex/skills/` 下，确认文件位置为 `~/.codex/skills/solidworks-project/SKILL.md`。已有同名技能时先备份本地修改。新会话示例：

> $solidworks-project 只读复核这套装配。按输入到输出记录转角，核对图纸和计算书，把未验证的项目单列出来。

实际读写 CAD 需要另行配置可用的 SolidWorks 和 SWMCP 或 API 接口。本仓库不附带这些软件。没有接口时可使用 [人工复核表](examples/review.csv) 和 [齿轮算例](skills/solidworks-project/references/gears.md)。

## 测试与贡献

```sh
python -m unittest discover -s tests -v
```

如需启用 GitHub Actions，请将 [测试模板](.github/tests.yml.example) 放到 .github/workflows/tests.yml 并提交。默认仅运行本地测试。

提交问题时请注明运行环境、复现命令、期望与实际结果。仅提交最小合成样例，去掉客户图纸、用户名、绝对路径与日志中的敏感信息。修改检查器时请补充回归测试。

采用 [MIT 许可证](LICENSE)。
