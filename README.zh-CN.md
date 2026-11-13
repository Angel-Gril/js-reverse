# js-reverse

一个面向 **Web API 的 JavaScript 逆向** Agent Skill：定位请求里的签名、令牌、Cookie 或密文从哪里来，
复现它，证明服务端真的接受它，并让结论在 SDK 下一次改版后仍然可用。

它是 skill，不是教程：一份短小的 `skills/js-reverse/SKILL.md`、按需加载的 references，以及可直接
运行在 Python 3.10+ 上的参数化脚本。

Proudly supported by the [LINUX DO](https://linux.do) community.

## 入口

`skills/js-reverse/SKILL.md` 是一套带门禁的流程。先看五条操作规则（O1–O5）、症状索引、五道门禁
（G1–G5）、十三个分类问题，以及六条“完成”定义。命中症状索引的一行就是停止信号：先加载它指向的文件，
再执行下一条命令。

第一条命令是 `python skills/js-reverse/scripts/doctor.py`：它报告这台机器实际支持哪些路线，以及
哪些宿主事实会让实验静默失效。`plan.py` 把一个目标转成所需能力、第一步和对应 reference。

## 它擅长什么

- 快速判断一个需求是否仅靠改客户端就能达成，以及哪一层才是决策层；
- 区分“结构合法的值”和“服务端接受的值”，用业务响应而不是 HTTP 200 验收；
- 用断点、调用栈、Scope 和 Hook 定位出值函数，而不是通读压缩代码；
- 复现标准与自定义的加密/编码，知道何时停止近似、直接抽取原函数；
- 把混淆与 JSVMP 变成可操作的 I/O 观察和运行时执行，而不是承诺完整反编译；
- 从 Electron/Node 的 `.jsc` 或 V8 cached bytecode 恢复 JavaScript：解析头部、定位版本、用匹配的 d8 反汇编，并明确反编译结果的边界；
- 在 vm/jsdom 里运行抽取出的 SDK，并判断何时应该改用真实运行时；
- 用对照实验、来源隔离和版本哈希让结论保持诚实。

## 结构

`SKILL.md`、references、scripts、templates 与 evidence 都在 `skills/js-reverse/` 内。仓库根目录
只放维护工具。

```
skills/js-reverse/SKILL.md          带门禁的流程
skills/js-reverse/references/       按需加载，一文一题；清单位于 routing.md
skills/js-reverse/scripts/          参数化、与路径无关的标准库 Python
skills/js-reverse/templates/        Node/Python 客户端、vm 沙箱、浏览器 Hook
skills/js-reverse/evals/            有/无 skill 的对照用例（骨架，未执行）
skills/js-reverse/evidence/         能力矩阵与已知限制
tests/                              可执行回归套件
```

## 安装

```
npx skills add <owner>/js-reverse --list
npx skills add <owner>/js-reverse --skill js-reverse -y
```

## 快速开始

```
python skills/js-reverse/scripts/doctor.py
python skills/js-reverse/scripts/plan.py sign-parameter
python skills/js-reverse/scripts/js_triage.py page-scripts/ --out runs/triage/
python skills/js-reverse/scripts/hookgen.py --type xhr --target /api/login --out runs/hooks.js
```

## 范围与诚实边界

仅用于自有系统、已授权样本和竞赛沙箱；仅供学习、研究与授权安全测试。它不附带目标数据、凭据或攻击载荷。
它不承诺破解服务端权威、不承诺通用 JSVMP 反编译器、不在授权之外绕过人机验证，也不对未测量的浏览器版本、
站点或日期作保证。完整边界见 `skills/js-reverse/references/coverage-and-limits.md`。

动手之前先读 `skills/js-reverse/references/pitfalls.md`：每一条都是“看起来正常”却被产出的失败。

## 维护

根目录六个工具不属于安装后的 skill：`check_repo.py`、`check_refs.py`、`check_routing.py`、
`check_commands.py`、`check_budget.py`、`build_scripts.py`。全绿还包括
`python -m pytest -q` 与 `mypy`/`flake8`。详见 `CONTRIBUTING.md`。
