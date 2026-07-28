# Life Tutor — 第一阶段：架构设计

> 原则：记忆质量 > 推理能力 > 用户体验

---

## 1. 技术栈选型

### 1.1 总览

| 层级 | 技术 | 理由 |
|------|------|------|
| **前端** | Next.js 14 (App Router) + TypeScript | SSR 非必需但未来可扩展；App Router 是主流方向 |
| **UI 组件** | shadcn/ui + Tailwind CSS | 轻量、可定制、不引入重型组件库 |
| **状态管理** | Zustand | 比 Redux 轻，够用 |
| **后端** | Python 3.12 + FastAPI | 异步支持好，Pydantic v2 数据校验，AI 生态成熟 |
| **ORM** | SQLAlchemy 2.0 (async) | 成熟稳定，async session 支持 |
| **迁移** | Alembic | SQLAlchemy 官方迁移工具 |
| **主数据库** | PostgreSQL 16 | 结构化数据 + pgvector 扩展，单库解决 |
| **向量存储** | pgvector (PostgreSQL 扩展) | 免额外服务，数据和向量在同一事务中 |
| **Embedding** | text-embedding-3-small (1536d) | OpenAI 兼容 API，成本低 |
| **LLM 推理** | gpt-4o-mini（提取 / 聊天 / 洞察） | 性价比最优，Ollama 本地模型作为可替换后端 |
| **容器化** | Docker Compose | PostgreSQL 一键启动 |

### 1.2 为什么不用独立向量数据库？

- MVP 数据量小（单人使用，几千条事件），pgvector 完全够用
- 免运维：不需要额外启动 Pinecone/Weaviate/ChromaDB
- 事务一致性：事件写入 + embedding 写入在同一事务中

### 1.3 为什么 gpt-4o-mini 而不是本地模型？

- MVP 优先验证"记忆质量"和"推理质量"，云端模型推理能力明显更强
- 架构上 LLM 是**可替换接口**，验证通过后可切到 Ollama 本地模型
- text-embedding-3-small 的 1536 维 embedding 质量也远超本地开源模型

### 1.4 目录结构

```
life-tutor/
├── docker-compose.yml          # PostgreSQL + pgvector
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI 入口
│   │   ├── core/
│   │   │   ├── config.py       # 环境变量 / 配置
│   │   │   ├── database.py     # async session + engine
│   │   │   └── llm.py          # LLM client 封装
│   │   ├── models/
│   │   │   ├── event.py        # Event（含 Decision 子类型）
│   │   │   ├── memory.py       # LongTermMemory + ShortTermItem
│   │   │   └── insight.py      # Insight 报告
│   │   ├── schemas/            # Pydantic request/response
│   │   ├── services/
│   │   │   ├── event_service.py
│   │   │   ├── memory_extractor.py   # 从事件提取长期记忆
│   │   │   ├── embedding_service.py  # 文本→向量
│   │   │   ├── rag_service.py        # 检索增强生成
│   │   │   ├── chat_service.py       # 对话逻辑
│   │   │   └── insight_generator.py  # 洞察生成
│   │   └── api/
│   │       ├── events.py
│   │       ├── chat.py
│   │       ├── memories.py
│   │       └── insights.py
│   ├── alembic/
│   └── requirements.txt
├── frontend/
│   ├── app/                    # Next.js App Router
│   ├── components/             # shadcn/ui + 业务组件
│   └── lib/                    # API client + types
└── docs/
    └── architecture.md
```

---

## 2. 核心数据模型

### 2.1 设计原则

1. **事件是唯一写入入口**：用户只录入事件，记忆由系统派生
2. **决策是事件的子类型**：`type` 字段区分 `life_event` / `decision`
3. **短期≠长期的前置状态**：两者是不同的认知范畴，不存在"升级"机制
4. **时间是一等公民**：所有实体带时间戳，决策有生命周期

### 2.2 ER 关系

```
Event ──(1:N)── LongTermMemory    ← 一个事件可提取多条长期记忆
Event ──(1:N)── ShortTermItem     ← 一个事件可关联今日活动
LongTermMemory ──(N:M)── Event    ← 一条长期记忆可引用多个源事件

Event.type = 'life_event' | 'decision'
Decision 继承 Event 所有字段 + prediction/actual_result/review_date
```

### 2.3 表结构

#### events（事件 / 决策）

```sql
CREATE TABLE events (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         TEXT NOT NULL DEFAULT 'default',

    -- 分类
    type            VARCHAR(20) NOT NULL CHECK (type IN ('life_event', 'decision')),
    category        VARCHAR(50),          -- 'education', 'career', 'research', 'personal', 'health'

    -- 核心内容
    title           VARCHAR(500) NOT NULL,
    description     TEXT,
    event_date      DATE NOT NULL,        -- 事件发生日期
    end_date        DATE,                 -- 可选结束日期

    -- 结构化反思字段
    motivation      TEXT,                 -- 为什么做
    outcome         TEXT,                 -- 结果如何
    lessons_learned TEXT,                 -- 学到了什么

    -- 决策专用字段（type=decision 时必填，life_event 时为 null）
    prediction      TEXT,                 -- 预期会发生什么
    actual_result   TEXT,                 -- 实际结果（事后填写）
    risk_assessment TEXT,                 -- 风险评估
    prediction_accuracy FLOAT,            -- 计算字段：预测准确率
    review_date     DATE,                 -- 计划回顾日期

    -- 元数据
    tags            JSONB DEFAULT '[]',
    importance      INTEGER DEFAULT 3 CHECK (importance BETWEEN 1 AND 5),

    -- 向量
    embedding       vector(1536),

    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_events_user_type ON events(user_id, type);
CREATE INDEX idx_events_date ON events(user_id, event_date DESC);
CREATE INDEX idx_events_embedding ON events USING ivfflat (embedding vector_cosine_ops);
```

#### long_term_memories（长期记忆）

```sql
CREATE TABLE long_term_memories (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         TEXT NOT NULL DEFAULT 'default',

    -- 分类：价值观 / 职业偏好 / 行为模式 / 技能 / 兴趣 / 教训
    category        VARCHAR(30) NOT NULL CHECK (
        category IN ('value', 'career_preference', 'behavior_pattern',
                     'skill', 'interest', 'lesson')
    ),

    -- 记忆内容（一句话陈述）
    content         TEXT NOT NULL,

    -- 证据类型：explicit = 用户明确表达，inferred = 系统推断
    evidence_type   VARCHAR(10) NOT NULL CHECK (evidence_type IN ('explicit', 'inferred')),

    -- 置信度
    confidence      FLOAT DEFAULT 0.5 CHECK (confidence BETWEEN 0 AND 1),

    -- 来源事件
    source_event_ids UUID[] NOT NULL,

    -- 当有新证据支持/反驳时更新
    supporting_count    INTEGER DEFAULT 1,
    contradicting_count INTEGER DEFAULT 0,

    -- 向量
    embedding       vector(1536),

    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_ltm_user_category ON long_term_memories(user_id, category);
CREATE INDEX idx_ltm_embedding ON long_term_memories USING ivfflat (embedding vector_cosine_ops);
```

#### short_term_items（短期条目 — 今日活动 / 目标 / 想法）

```sql
CREATE TABLE short_term_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         TEXT NOT NULL DEFAULT 'default',

    type            VARCHAR(20) NOT NULL CHECK (type IN ('goal', 'activity', 'thought')),
    content         TEXT NOT NULL,

    -- 关联的事件（可选）
    related_event_id UUID REFERENCES events(id),

    -- 自动过期
    expires_at      TIMESTAMPTZ NOT NULL DEFAULT NOW() + INTERVAL '24 hours',

    -- 向量
    embedding       vector(1536),

    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_sti_user_expires ON short_term_items(user_id, expires_at);
```

#### insights（洞察报告）

```sql
CREATE TABLE insights (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         TEXT NOT NULL DEFAULT 'default',

    title           VARCHAR(500) NOT NULL,
    content         TEXT NOT NULL,         -- 完整的洞察文本
    category        VARCHAR(30),

    period_start    DATE,
    period_end      DATE,

    source_event_ids    UUID[],
    source_memory_ids   UUID[],

    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 2.4 短期 vs 长期：概念界定

| 维度 | 短期记忆 | 长期记忆 |
|------|----------|----------|
| **时间跨度** | 今天 / 24 小时内 | 终生 |
| **内容类型** | 今日目标、活动、临时想法 | 价值观、职业偏好、行为模式、技能、兴趣、教训 |
| **来源** | 用户直接输入 / 从今日事件关联 | 系统从事件中提取（LLM pipeline） |
| **生命周期** | 24 小时后自动过期 | 永久，新证据可调整置信度 |
| **检索用途** | 今天的对话上下文 | 个性化推理的核心依据 |
| **示例** | "今天要写论文第三章" | "hanna 在技术挑战性高、自主权大的项目中表现最好" |

---

## 3. 记忆系统的运作机制

### 3.1 写入流程

```
用户创建事件
    │
    ├── 写入 events 表
    ├── 生成 embedding → 存入 events.embedding
    │
    └── 触发记忆提取 pipeline（异步）:
        │
        ├── LLM 分析事件文本
        ├── 提取候选长期记忆（一句话） + 分类 + evidence_type
        ├── 与已有长期记忆做语义去重:
        │   ├── 相似度 > 0.9 → 更新已有记忆（supporting_count++）
        │   ├── 相似度 0.7~0.9 → 合并或新建
        │   └── 相似度 < 0.7 → 新建记忆
        ├── 生成 embedding → 存入长期记忆
        └── 写入 long_term_memories 表
```

### 3.2 检索流程（RAG — 回答用户提问时）

```
用户提问: "我该不该跳槽？"
    │
    ├── 生成 query embedding
    ├── 向量检索（cosine similarity）:
    │   ├── events 表: top-10 相关事件
    │   ├── long_term_memories 表: top-10 相关长期记忆
    │   └── short_term_items 表: 今日相关上下文
    │
    ├── 检索结果排序 + 去重
    ├── 构建 prompt:
    │   ┌─────────────────────────────────────────┐
    │   │ 你是 Life Tutor，一个了解 hanna 的 AI。  │
    │   │                                         │
    │   │ ## hanna 的长期记忆                      │
    │   │ - 价值观：自主权、技术深度 ...            │
    │   │ - 行为模式：在 X 情况下表现最好 ...        │
    │   │                                         │
    │   │ ## 相关事件                              │
    │   │ - 2023: 加入 KAUST ...                   │
    │   │ - 2025: 离开某公司（缺乏自主权导致）       │
    │   │                                         │
    │   │ ## hanna 的问题                          │
    │   │ "我该不该跳槽？"                          │
    │   │                                         │
    │   │ 请基于以上信息给出个性化建议。            │
    │   └─────────────────────────────────────────┘
    │
    └── LLM 生成回复
```

### 3.3 记忆更新策略

三种更新触发方式：

**A. 事件驱动更新（实时）**
- 每次创建事件，自动运行记忆提取 pipeline
- 新记忆与旧记忆做语义去重和置信度调整

**B. 回顾驱动更新（用户主动）**
- 回顾决策：用户填写 `actual_result`，系统计算 `prediction_accuracy`
- 更新相关长期记忆的 `supporting_count` / `contradicting_count`

**C. 洞察驱动更新（周期性）**
- 生成洞察报告时，识别模式变化
- 例如："过去 6 个月，行为模式 X 被 3 次验证 → 置信度从 0.5 提升到 0.9"

---

## 4. MVP 开发路线图

### Phase 0: 基础设施搭建（Day 1）

| # | 任务 | 产出 |
|---|------|------|
| 0.1 | Docker Compose 配置（PostgreSQL 16 + pgvector） | `docker-compose.yml` |
| 0.2 | FastAPI 项目骨架 + 配置管理 | `backend/app/main.py`, `config.py` |
| 0.3 | SQLAlchemy async engine + session | `backend/app/core/database.py` |
| 0.4 | 数据库迁移：创建所有表 | Alembic migration |
| 0.5 | Next.js 项目初始化 + shadcn/ui | `frontend/` 基础框架 |
| 0.6 | LLM client 封装（OpenAI 兼容接口） | `backend/app/core/llm.py` |

### Phase 1: 事件系统 — 核心写入链路（Day 2-3）

| # | 任务 | 产出 |
|---|------|------|
| 1.1 | Event CRUD API | `POST/GET/PUT/DELETE /api/events` |
| 1.2 | Decision 子类型支持（额外字段校验） | 同 API，type=decision 时要求 prediction |
| 1.3 | Embedding Service: 事件文本 → 向量 | `services/embedding_service.py` |
| 1.4 | 事件表单页面（前端） | `components/EventForm.tsx` |
| 1.5 | 事件时间线展示（前端） | `components/Timeline.tsx` |

### Phase 2: 记忆系统 — 从事件到知识（Day 3-5）

| # | 任务 | 产出 |
|---|------|------|
| 2.1 | Memory Extractor: LLM 从事件提取长期记忆 | `services/memory_extractor.py` |
| 2.2 | 记忆去重 + 置信度更新逻辑 | 同上文件 |
| 2.3 | ShortTermItem 管理 API | `POST/GET /api/memories/short-term` |
| 2.4 | 长期记忆查询 API | `GET /api/memories/long-term` |

### Phase 3: RAG + Chat — 个性化对话（Day 5-7）

| # | 任务 | 产出 |
|---|------|------|
| 3.1 | RAG Service: 向量检索 + 上下文构建 | `services/rag_service.py` |
| 3.2 | Chat Service: prompt 组装 + LLM 调用 | `services/chat_service.py` |
| 3.3 | Chat API | `POST /api/chat` |
| 3.4 | Chat 界面（前端） | `components/ChatInterface.tsx` |

### Phase 4: 决策系统 — 预测 vs 实际（Day 7-8）

| # | 任务 | 产出 |
|---|------|------|
| 4.1 | 决策回顾 API：填写 actual_result | `PUT /api/events/{id}/review` |
| 4.2 | 预测准确性计算 | `services/event_service.py` |
| 4.3 | 决策日志页面（前端） | `components/DecisionLog.tsx` |

### Phase 5: 洞察生成（Day 8-10）

| # | 任务 | 产出 |
|---|------|------|
| 5.1 | Insight Generator: LLM 分析所有事件+记忆 | `services/insight_generator.py` |
| 5.2 | 洞察报告 API | `POST/GET /api/insights` |
| 5.3 | 回顾摘要 API（最近 N 天的模式变化） | `GET /api/insights/summary` |
| 5.4 | 洞察展示页面（前端） | `components/InsightCard.tsx` |

### Phase 6: Dashboard 集成（Day 10-12）

| # | 任务 | 产出 |
|---|------|------|
| 6.1 | Dashboard 主页面布局 | `app/page.tsx` |
| 6.2 | 导航 + 路由 | 全局 layout |
| 6.3 | 端到端测试 | API + 前端联动验证 |

---

## 5. API 设计速览

```
POST   /api/events              # 创建事件（含决策）
GET    /api/events              # 事件列表（分页、筛选）
GET    /api/events/{id}         # 事件详情
PUT    /api/events/{id}         # 更新事件
DELETE /api/events/{id}         # 删除事件
PUT    /api/events/{id}/review  # 回顾决策（填写 actual_result）

POST   /api/memories/short-term # 添加短期条目
GET    /api/memories/short-term # 今日短期条目
GET    /api/memories/long-term  # 长期记忆列表

POST   /api/chat                # 发送消息，返回个性化回复

POST   /api/insights/generate   # 手动生成洞察
GET    /api/insights             # 洞察列表
GET    /api/insights/summary     # 回顾摘要
```

---

## 6. LLM Prompt 设计原则

### 6.1 记忆提取 Prompt（核心）

```
你是一个记忆提取系统。分析以下生活事件，提取：
1. 用户明确表达的价值观、偏好、信念 → category=value, evidence_type=explicit
2. 用户的行为模式、工作习惯 → category=behavior_pattern, evidence_type=inferred
3. 用户的技能或兴趣变化 → category=skill/interest
4. 从事件中学到的教训 → category=lesson

每条输出一句话，格式：
{category}|{evidence_type}|{content}|{confidence(0-1)}

注意：只提取经得起时间考验的信息，不要提取一次性细节。
```

### 6.2 Chat Prompt（个性化核心）

```
你是 Life Tutor，一个深入了解 hanna 的 AI 伴侣。

## hanna 的长期记忆
{retrieved_long_term_memories}

## 相关事件
{retrieved_events}

## 今日上下文
{retrieved_short_term}

## hanna 的提问
{user_question}

请基于上述信息给出回答。不要给泛泛的建议——你必须引用 hanna 的历史
来推理。如果你找不到足够的相关信息来个性化回答，请坦诚说明，
而不是给出通用建议。
```

---

## 7. 关键设计决策记录

| 决策 | 理由 |
|------|------|
| 单表 events 含 decision 子类型 | 避免过早抽象，事件和决策的核心字段 80% 相同 |
| pgvector 而非独立向量库 | MVP 数据量小，减少运维复杂度 |
| 长期记忆为 LLM 提取产物 | 避免用户手动维护记忆导致的数据不一致 |
| 短期记忆 24h 过期 | 不追求复杂的"衰减→升级"机制，短/长期在概念上就是分离的 |
| 不做主动推送 | MVP 验证内核质量，通知系统留到 v2 |

---

**下一步：确认此架构后，进入第二阶段实施。**
