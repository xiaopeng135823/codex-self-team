# codex-self-team

一条命令，在任意仓库里搭好 **Codex 四角色自组队**：
planner（规划）、worker（执行）、tester（测试）、reviewer（审查），
靠文件协调，不靠聊天记录。

## 为什么

一个代理自己规划、自己写、自己测、自己审，必然给自己放水。
这套脚手架把四件事三重隔离：

| 角色 | 写代码？ | 职责 |
|---|---|---|
| **planner** | 否 | 把需求拆成任务卡：目标、验收标准、允许修改的文件白名单、测试命令 |
| **worker** | 是，仅限白名单 | 只实现一张任务卡，白名单外一律不动 |
| **tester** | 否（只写报告） | 真的跑测试/构建，把证据写进 `.ai-team/review/test-report.md` |
| **reviewer** | 否（只读） | 对照任务卡**和 tester 报告**审 diff → APPROVE / REQUEST CHANGES |

- **会话隔离**：每个角色是独立子代理会话
- **权限隔离**：tester 不能改源码，reviewer 只读
- **证据隔离**：reviewer 信测试报告，不信 worker 的自述

没有 tester 报告 + reviewer 放行，代码不进 main。

## 安装与使用

```bash
pip install codex-self-team   # Python 3.11+，零运行时依赖
cd your-repo
codex-self-team init          # 生成 .codex/agents 四角色 + .ai-team 协调层
codex-self-team doctor        # 随时校验脚手架是否完整
```

每个角色可单独指定模型（强模型做规划/审查、快模型做测试、
reviewer 用不同模型家族避免和 worker 同盲区）：

```bash
codex-self-team init --model-planner <强模型> --model-worker <强模型> \
  --model-tester <快模型> --model-reviewer <另一家族模型>
```

`init` 默认不覆盖已有文件，加 `--force` 才覆盖；不动全局 `~/.codex/config.toml`。

## 每单流程

1. 主会话把需求给 **planner** → 任务卡落 `.ai-team/tasks/`
2. **worker** 在白名单内实现
3. **tester** 跑任务卡里的命令 → `.ai-team/review/test-report.md`
4. **reviewer** 审 diff + 报告 → 放行或打回
5. 主会话只在放行后合并；一个需求一个主会话，状态全在 `.ai-team/` 文件里

## 许可证

MIT，见 [LICENSE](LICENSE)。
