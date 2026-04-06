---
name: my-daily-briefing
description: |
  每日智能晨报助手——专为财经投资、AI科技、美容护理、社交热点四大板块定制。
  每天早上8点自动抓取各平台数据，生成结构化日报。
  触发词示例：
  - "生成今日晨报"
  - "今天的热点是什么"
  - "财经板块最新动态"
  - "AI科技今日热搜"
  - "美容护理行业资讯"
  - "给我看今天的日报"
---

# 🌅 每日智能晨报助手 (My Daily Briefing)

> 专属定制版晨报技能，聚焦四大板块：财经经济 · AI科技 · 美容护理 · 社交热点

## 快速启动

```bash
# 生成完整晨报（推荐）
python3 ~/.workbuddy/skills/my-daily-briefing/scripts/daily_briefing.py

# 只看特定板块
python3 ~/.workbuddy/skills/my-daily-briefing/scripts/daily_briefing.py --section finance
python3 ~/.workbuddy/skills/my-daily-briefing/scripts/daily_briefing.py --section tech
python3 ~/.workbuddy/skills/my-daily-briefing/scripts/daily_briefing.py --section beauty
python3 ~/.workbuddy/skills/my-daily-briefing/scripts/daily_briefing.py --section social
```

---

## 四大内容板块

### 💰 板块一：财经经济

**重点关注内容（MUST COVER）：**
- 🥇 黄金、白银、铂金等贵金属价格动态
- 🔶 铜、铝、锌等有色金属期货
- 🛢️ 原油、铁矿石、螺纹钢、大宗商品期货
- 💻 芯片、存储（HBM/NAND）、半导体行业动态
- 🛒 消费、零售、大消费赛道、现金流分析
- 💊 制药、生物医疗、创新药、GLP-1板块
- 📈 A股、港股重要个股与指数动态

**数据来源优先级：**
1. 华尔街见闻（WallStreetCN）— 最优先
2. 36氪财经频道
3. 新浪财经（补充）

**关键词扩展策略（CRITICAL）：**
```
黄金 → 黄金,gold,XAUUSD,金价,贵金属,避险
白银 → 白银,silver,XAGUSD,白银价格
有色金属 → 铜,铝,锌,有色金属,大宗商品,铁矿石,螺纹钢
期货 → 期货,大宗商品,原油,铜期货
芯片 → 芯片,半导体,英伟达,AMD,TSMC,台积电,存储,HBM,AI芯片,NAND
消费现金流 → 消费,零售,白酒,茅台,电商,现金流,FCF
制药 → 制药,医药,创新药,生物科技,CXO,GLP-1,减肥药,司美格鲁肽
A股 → A股,上证,沪深,涨停,跌停,主力资金,北向资金
```

---

### 🤖 板块二：科技 & AI

**重点关注内容（MUST COVER）：**
- 🌍 **海外AI博主最新内容**（HackerNews热帖、X/Twitter AI讨论、YouTube博主）
- 🧠 大模型新版本发布（GPT、Claude、Gemini、Llama、DeepSeek等）
- 🤖 **AI应用与工具产品**（Cursor、Windsurf、Copilot、AI SaaS）
- 🔧 **智能体（Agent）最新进展**（MCP、AutoGPT、多智能体框架）
- 📦 GitHub 趋势项目
- 🏢 科技公司战略动态

**数据来源优先级：**
1. Hacker News（海外AI热门讨论）
2. Product Hunt（AI新产品）
3. GitHub Trending
4. V2EX 技术区

**关键词扩展策略（CRITICAL）：**
```
海外AI博主 → HackerNews高分AI帖, X/Twitter AI讨论聚合
大模型 → AI,LLM,GPT,Claude,Gemini,Llama,DeepSeek,Grok,大模型,o3,o4
智能体 → Agent,智能体,AutoGPT,AI工作流,MCP,Tool Use,多智能体
AI应用 → AI应用,AI工具,Cursor,Windsurf,Copilot,AI绘画,Midjourney,Sora,Veo
```

---

### 💄 板块三：美容护理

**重点关注内容（MUST COVER）：**
- 🧪 护肤品成分科学（烟酰胺、视黄醇/A醇、神经酰胺、透明质酸、SPF防晒等）
- 🏷️ 美妆品牌动态（国货美妆：珀莱雅/可复美；国际大牌：兰蔻/雅诗兰黛/SK-II）
- 💉 医美行业新政与技术（水光针、玻尿酸、热玛吉、肉毒素）
- 📕 **小红书热议美容话题**（成分党讨论、好物种草）
- 🌹 香水、香氛赛道
- 💇 护发、美发行业

**数据来源优先级：**
1. **化妆品观察（品观网）**— RSS直连 `www.pinguan.com/rss`，品牌/成分/渠道行业深度报道
2. **青眼**— 搜狗微信公众号搜索，化妆品行业独家报道与深度分析
3. 小红书（最权威的美容护理内容平台）
4. 微博美妆热搜（实时讨论）
5. 36氪消费频道（行业资讯）
6. 新浪财经消费板块

**关键词扩展策略（CRITICAL）：**
```
护肤 → 护肤,成分,烟酰胺,A醇,视黄醇,神经酰胺,透明质酸,SPF,防晒
美妆 → 美妆,口红,粉底,眼影,国货美妆,大牌平替,色号
医美 → 医美,水光针,玻尿酸,热玛吉,超声刀,肉毒素
品牌 → 珀莱雅,可复美,修丽可,兰蔻,雅诗兰黛,SK-II,欧莱雅,资生堂
香水 → 香水,香氛,调香,niche香,小众香,淡香
```

---

### 📱 板块四：社交媒体热点 Top 10

**覆盖平台（完整版）：**
| 平台 | 内容 | 数量 | 状态 |
|------|------|------|------|
| 🔴 微博 | 实时热搜榜 | Top 10 | ✅ 多重备用 |
| 🎵 抖音 | 热点榜 | Top 10 | ✅ 与头条同源 |
| 📡 新浪 | 热点新闻 | Top 10 | ✅ RSS接口 |
| 📰 今日头条 | 热榜 | Top 10 | ✅ 官方API |
| 📕 小红书 | 热门话题 | Top 8 | ✅ 搜索聚合 |
| 💡 知乎 | 热榜 | Top 10 | ⚠️ 偶发限流 |

---

## 晨报输出格式规范

生成晨报时，**严格按照以下格式输出**：

```markdown
# 🌅 [日期] 每日晨报

> 生成时间：[时间] | 数据来源：微博·抖音·新浪·头条·小红书·知乎·华尔街见闻·HackerNews·GitHub

---

## 💰 财经经济板块
> 重点关注：黄金/白银/有色金属 · 期货大宗 · 芯片存储 · 消费现金流 · 制药医药 · A股港股

### 今日财经要闻 Top 10
1. **[标题](链接)** — [来源] [时间]
   > [一句话摘要：数字+趋势+影响]

---

## 🤖 科技 & AI 板块
> 重点关注：大模型新进展 · AI应用产品 · 智能体Agent · 海外AI博主内容

### 🌍 海外 AI 热门讨论
1. **[标题](链接)** — `HackerNews`
   > [摘要]

### 🤖 AI 应用 & 智能体动态
1. **[标题](链接)** — `Product Hunt`

### 🔥 GitHub 今日趋势 Top 5
1. [项目名](链接) ⭐[星数] — [一句话介绍]

---

## 💄 美容护理板块
> 重点关注：护肤成分 · 美妆品牌 · 医美行业 · 香水香氛 · 小红书热议

### 行业动态 Top 8
1. **[标题](链接)** — [来源]
   > [摘要]

### 💬 微博美容热议话题
- 🔥 [话题] [热度] [标签]

### 📕 小红书美容热门话题
- [话题]

---

## 📱 社交媒体热点 Top 10
> 覆盖平台：微博 · 抖音 · 新浪 · 小红书 · 知乎

### 🔴 微博实时热搜
| 排名 | 话题 | 热度 | 标签 |
| ... |

### 🎵 抖音热点榜
1. [话题] [热度]

### 📡 新浪热点
1. [新闻]

### 📰 今日头条热榜
1. [话题] [热度]

### 📕 小红书热门话题
1. [话题]

### 💡 知乎热榜
1. [问题] [热度]

---

*🤖 晨报由 my-daily-briefing skill 自动生成 | 下次推送：明天 08:00*
```

---

## 注意事项

- 微博热搜：多重备用接口保障稳定性
- 抖音热点：与今日头条同源，通过头条API type=2 获取
- 新浪热点：通过新浪RSS聚合接口获取
- 小红书：优先API，备用关键词搜索话题页
- 知乎：接口偶发性限流，知乎暂时不可用时不影响其他板块
- 报告自动保存至：`~/.workbuddy/skills/my-daily-briefing/reports/YYYY-MM-DD.md`
