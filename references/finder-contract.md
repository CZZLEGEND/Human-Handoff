# Finder 接口契约（具体“找人工渠道”实现规范）

`scripts/find_human.py` 已实现 CLI、参数解析和统一返回结构。**尚未实现的是核心函数 `find_channels(query)`**：给定结构化查询，返回经验证的可用人工客服渠道列表。

## 实现位置

编辑 `scripts/find_human.py` 中的 `find_channels(query: dict) -> list[dict]`，当前会抛出 `FinderNotImplemented`。实现后把返回的渠道列表填入标准 envelope，CLI 会自动输出 `status: "ok"` 或 `no_match`。

不要编造渠道或联系方式。每个渠道必须来自可核实来源，例如：

- 官方帮助中心/联系我们页面
- 官方 App 内的客服入口
- 官方公开的客服电话/邮箱/认证账号
- 用户提供的官方入口信息

## 输入查询（query）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `brand` | string \| null | 品牌/公司/服务名称 |
| `product` | string \| null | 产品线或业务（如信用卡、快递、会员） |
| `issue` | string | 用户问题的自然语言描述 |
| `issue_category` | string \| null | 问题分类，见下方枚举 |
| `region` | string \| null | 地区代码，如 `CN`、`HK`、`US` |
| `language` | string | 语言代码，如 `zh-CN`、`en-US` |
| `preferred_channels` | string[] | 用户偏好渠道类型，可为空 |
| `customer_tier` | string \| null | 可选，客户等级/会员信息 |

`issue_category` 建议取值：`billing`、`refund`、`account`、`security`、`fraud`、`complaint`、`logistics`、`technical`、`general`、`other`。

## 输出渠道（单个 element）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | 渠道唯一标识，稳定且可读 |
| `name` | 是 | 渠道显示名，如“XX 银行信用卡客服热线” |
| `type` | 是 | 见 `channel-types.md` 的类型枚举 |
| `label` | 否 | 简短标签，如“推荐”“7x24” |
| `contact` | 是 | 号码、网址、邮箱、入口路径或地址 |
| `entry_steps` | 否 | 进入路径步骤数组 |
| `best_for` | 否 | 适用场景数组 |
| `availability` | 否 | `{ "hours": "...", "timezone": "...", "currently_open": true/false/null }` |
| `languages` | 否 | 支持语言代码数组 |
| `regions` | 否 | 适用地区数组 |
| `requires_account` | 否 | 是否必须登录/持有账号 |
| `expected_response_time` | 否 | 预计响应/排队时间，未确认填 `null` |
| `cost` | 否 | 费用说明，如 `free`、`local_rate`、`toll_free` |
| `accessibility` | 否 | 无障碍支持说明 |
| `source_url` | 是 | 验证来源 URL（用户提供时可为 `"user_provided"`） |
| `verified_at` | 是 | 信息核验日期 `YYYY-MM-DD` |
| `confidence` | 否 | `high` / `medium` / `low` |
| `notes` | 否 | 补充说明或风险提示 |

## 返回 envelope

CLI 输出的 JSON 结构：

```json
{
  "status": "ok | no_match | not_implemented | error",
  "query": { "...": "规范化后的查询" },
  "channels": [],
  "notes": "",
  "next_action": ""
}
```

- `find_channels(query)` 返回空列表时，CLI 输出 `status: "no_match"`。
- `find_channels` 抛出 `FinderNotImplemented` 时，输出 `status: "not_implemented"`，退出码 3。
- 其他异常输出 `status: "error"`，退出码 4。

## 实现要求

1. **真实性**：只返回可核实的官方渠道，不能凭记忆编造号码、网址或营业时间；不确定的字段留 `null` 并在 `notes` 说明。
2. **来源与时效**：每个渠道必须有 `source_url` 和 `verified_at`；结果过期应重新验证或降低 `confidence`。
3. **地区与语言**：优先匹配 `region` 和 `language`，不要把其他国家/语言的号码推荐给用户。
4. **安全**：警惕仿冒客服/钓鱼号码，只信任官方域名和官方认证入口；不要把用户敏感信息发送给未验证的第三方。
5. **排序**：返回前按 `channel-types.md` 的排序规则排序，或由调用方排序并在 `notes` 说明。
6. **隐私**：不要把用户敏感信息写入日志或持久缓存。
7. **健壮性**：网络或解析失败时给出明确 `error`，不要返回猜测结果。

## 验证方式

实现后运行：

```bash
python scripts/find_human.py --brand "示例银行" --product "信用卡" --issue "未授权扣款" --issue-category billing --region CN --language zh-CN --prefer chat,phone --json
```

检查返回的 `channels` 字段是否完整、`source_url` 是否可访问、服务时间是否与官方一致。
