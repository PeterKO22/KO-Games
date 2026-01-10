> **Games Built by Children for Children, using AI Tools. Auto playing, make role stronger by answer questions.**

# KO-Games 🎮

[![Version](https://img.shields.io/badge/version-0.2.1-blue.svg)](https://github.com/your-repo/KO-Games)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-yellow.svg)](https://python.org)

**KO 游戏中心** - 专为 5-12 岁小朋友设计的教育游戏平台

通过游戏化学习，让孩子在玩游戏的同时掌握数学、英语、语文、科学等知识。核心理念是"**答题助威**"：孩子通过答对题目获取能量，能量可用于释放技能帮助游戏角色战斗。

### 🖼️ 预览

**游戏中心首页**

![KO游戏中心首页](assets/homepage.png)

**游戏答题界面** - 上方是游戏画面，下方是答题区和技能区

![游戏答题界面](assets/gameplay.png)

---

## 📖 目录

- [快速启动](#-快速启动)
- [功能特色](#-功能特色)
- [平台架构](#-平台架构)
- [KOCore 答题助威系统](#-kocore-答题助威系统)
- [页面导航](#-页面导航)
- [游戏开发规范](#-游戏开发规范)
- [题库管理](#-题库管理)
- [API 接口](#-api-接口)
- [目录结构](#-目录结构)

---

## 🚀 快速启动

> **重要**: KO Games 需要通过 Python 服务器启动，支持题库管理、游戏进度保存等功能。

### 方式一：使用启动脚本（推荐）

**macOS/Linux:**
```bash
cd KO-Games
./start.sh
```

**Windows:**
```cmd
cd KO-Games
start.bat
```

### 方式二：直接启动服务器

```bash
cd KO-Games
python3 game_server.py
```

服务器启动后会自动打开浏览器，访问 `http://localhost:8070`

### 系统要求

- Python 3.6+
- 现代浏览器（Chrome、Firefox、Safari、Edge）

### 停止服务器

在终端中按 `Ctrl+C` 停止服务器。

---

## ✨ 功能特色

### 🎯 答题助威系统
- **自动战斗**：游戏角色自动进行战斗，无需手动操作
- **答题充能**：通过答对题目积攒能量
- **难度选择**：简单(x1)、中等(x3)、困难(x6) 不同倍率
- **技能释放**：使用能量释放必杀技或增益效果

### 📚 多学科题库
- **数学**：算术、几何、逻辑思维
- **英语**：单词、语法
- **语文**：古诗、汉字、成语
- **科学**：物理、化学、生物、天文
- **趣味**：谜语、脑筋急转弯

### 🛡️ 家长控制
- 选择开放的题目类型
- 控制可玩的游戏
- 设置游戏时间限制

### 🎨 创意中心
- 小朋友可以描述游戏创意
- AI Agent 自动生成游戏代码
- 家长审核后发布

### 💾 进度保存
- 游戏进度自动保存到本地
- 能量值跨游戏通用
- 24小时内有效

---

## 🏗️ 平台架构

```
┌─────────────────────────────────────────────────────────────┐
│                    KO Game Center (index.html)              │
├─────────────┬─────────────┬─────────────┬──────────────────┤
│ 🎮 游戏列表  │ 📚 题库管理  │ 🛡️ 家长控制  │ ✨ 创意中心      │
├─────────────┴─────────────┴─────────────┴──────────────────┤
│                     KOCore.js 核心框架                      │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│  │ 答题板   │ │ 能量系统 │ │ 技能系统 │ │ 进度管理 │          │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
├─────────────────────────────────────────────────────────────┤
│                   Python Backend (game_server.py)           │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│  │ 题库API  │ │ 游戏API  │ │ 配置API  │ │ AI Agent │          │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 KOCore 答题助威系统

### 核心机制

1. **自动战斗 (Auto-Battle)**
   - 游戏角色自动攻击敌人
   - 玩家通过答题支援战斗

2. **答题充能**
   - 屏幕下方固定答题板
   - 三道题同时显示，点击正确答案
   - 答对获得能量（简单+1、中等+3、困难+6）
   - 答错扣除一半能量（简单-1、中等-2、困难-3），错题需重新作答

3. **能量系统**
   - 能量在所有游戏中通用
   - 可用于释放技能
   - 自动保存到本地存储

4. **技能系统**
   - **必杀技**：游戏专属大招
   - **专属增益**：游戏特定的增强效果
   - **通用增益**：手工接管、血量恢复、变身增强等

5. **关卡进程**
   - 每答对 10 题（10, 20）：进入"能量补充"阶段
   - 答对 30 题后：触发 BOSS 战

### 手工接管模式

- 消耗 20 能量激活
- 获得 60 秒完全控制权
- 使用键盘/鼠标直接控制角色

---

## 📱 页面导航

| 页面 | 路径 | 说明 |
|------|------|------|
| 🎮 游戏中心 | `/index.html` | 游戏列表、新手指南、登录入口 |
| 📚 题库管理 | `/questions.html` | 查看、导入、导出题目 |
| 🛡️ 家长控制 | `/settings.html` | 设置题目类型和允许的游戏 |
| ✨ 创意中心 | `/create.html` | 描述创意，AI 生成游戏 |
| ⚙️ 管理后台 | `/admin.html` | 题目审核、游戏管理、系统配置 |

### 用户登录

1. 点击右上角用户头像
2. 输入用户名和密码注册/登录
3. 登录后解锁"创作游戏"功能

### 管理员登录

- 访问 `/admin.html`
- 默认账号：`admin`
- 默认密码：`adm123`

---

## 🎮 游戏开发规范

### 目录结构

每个游戏独立存放在一个目录中：

```
game_name/
├── game_name_idea.md      # 游戏创意文档（必须）
├── game_name_game.html    # 游戏实现代码（必须）
├── info.json              # 游戏元数据（必须）
└── thumbnail.svg          # 游戏封面图（必须）
```

### info.json 格式

```json
{
  "id": "game_name",
  "title": "游戏标题",
  "description": "游戏描述",
  "tags": ["标签1", "标签2"],
  "author": "作者",
  "entry": "game_name_game.html",
  "date": "2025-01-01"
}
```

### KOCore 接入示例

```javascript
// 游戏状态变量
let playerHP = 10, maxHP = 10;
let playerDamage = 1;
let playerDefense = 1; // 1 = 正常, 0.7 = 减伤30%

KOCore.init({
    // ===== 必须定义：技能列表 =====
    boosts: [
        // 必杀技（至少1个）：高能量消耗，强力效果
        { id: 'ultimate_skill', name: '全屏清空', cost: 15, type: 'ultimate', 
          icon: '<svg>...</svg>', desc: '消灭全部敌人' },
        
        // 专属增益（至少1个）：中等能量消耗，游戏特有增强
        { id: 'game_buff', name: '护盾强化', cost: 6, type: 'exclusive',
          icon: '<svg>...</svg>', desc: '免伤5秒' }
    ],
    
    // ===== 必须实现：游戏初始化 =====
    onInit: (container) => {
        // 创建游戏画布、初始化角色等
    },
    
    // ===== 必须实现：游戏流程控制 =====
    onStart: () => { gameState = 'playing'; },
    onPause: () => { gameState = 'paused'; },
    onResume: () => { gameState = 'playing'; },
    
    // ===== 必须实现：手工接管模式 =====
    onManualStart: () => { 
        // 启用键盘/鼠标控制
        enablePlayerControl = true;
    },
    onManualEnd: () => { 
        // 恢复自动战斗
        enablePlayerControl = false;
    },
    
    // ===== 必须实现：通用增益回调 =====
    // 生命恢复（amount: 恢复量）
    onBuffHeal: (amount) => {
        playerHP = Math.min(playerHP + amount, maxHP);
        updateHPDisplay();
    },
    
    // 攻击增强（multiplier: 伤害倍率, duration: 持续秒数）
    onBuffAtk: (multiplier, duration) => {
        playerDamage *= multiplier;
        setTimeout(() => { playerDamage /= multiplier; }, duration * 1000);
    },
    
    // 防御增强（multiplier: 受伤倍率, duration: 持续秒数）
    onBuffDef: (multiplier, duration) => {
        playerDefense = multiplier;
        setTimeout(() => { playerDefense = 1; }, duration * 1000);
    },
    
    // ===== 必须实现：BOSS战 =====
    onBossWarning: () => {
        spawnBoss();
    },
    
    // ===== 必须实现：专属技能触发 =====
    onBoostTrigger: (id) => {
        if (id === 'ultimate_skill') {
            // 必杀技效果：清空全屏敌人
            enemies.forEach(e => e.hp = 0);
            createExplosionEffect();
        } else if (id === 'game_buff') {
            // 专属增益效果：护盾
            activateShield(5000);
        }
    }
});

// 受伤时应用防御减伤
function takeDamage(dmg) {
    const actualDamage = dmg * playerDefense;
    playerHP -= actualDamage;
}
```

### 技能类型

| 类型 | 说明 | 能量消耗 | 示例 |
|------|------|---------|------|
| `ultimate` | **必杀技** - 高端效果，一击逆转 | 15-20+ | 全屏清空、瞬间转移、时间暂停 |
| `exclusive` | **专属增益** - 游戏特有增强 | 5-10 | 护盾、加速、变身 |
| 通用增益 | 由 KOCore 自动提供 | 8-20 | 手工接管、生命恢复、攻防增强 |

**设计原则：**
- 必杀技是"大招"，需要积攒大量能量才能释放，但效果震撼
- 专属增益是"小技能"，能量消耗适中，可以频繁使用
- 通用增益是所有游戏都有的基础能力

### 通用增益系统

KOCore 自动提供以下通用增益，游戏可选择性实现对应回调：

| 增益 | 能量消耗 | 效果 | 回调函数 |
|------|---------|------|----------|
| 🎮 手工接管 | 20 | 60秒完全控制角色 | `onManualStart` / `onManualEnd` |
| 💚 生命恢复 | 8 | 恢复生命值 | `onBuffHeal(amount)` |
| ⚔️ 攻击增强 | 10 | 伤害+50%，持续10秒 | `onBuffAtk(multiplier, duration)` |
| 🛡️ 防御增强 | 10 | 减伤30%，持续10秒 | `onBuffDef(multiplier, duration)` |

**注意**：如果游戏未实现对应回调，使用该增益时会提示"无效"并退还能量。

#### 实现示例

```javascript
KOCore.init({
    // ... 其他配置 ...
    
    // 生命恢复回调
    onBuffHeal: (amount) => {
        playerHP = Math.min(playerHP + amount, maxHP);
        updateHPBar();
    },
    
    // 攻击增强回调
    onBuffAtk: (multiplier, duration) => {
        playerDamage *= multiplier;
        setTimeout(() => {
            playerDamage /= multiplier;
        }, duration * 1000);
    },
    
    // 防御增强回调
    onBuffDef: (multiplier, duration) => {
        playerDefense = multiplier; // 受到伤害的倍率
        setTimeout(() => {
            playerDefense = 1;
        }, duration * 1000);
    },
    
    // 手工接管回调
    onManualStart: () => {
        enablePlayerControl();
    },
    onManualEnd: () => {
        disablePlayerControl();
    }
});
```

---

## 📚 题库管理

### 题目格式

```json
{
  "id": 1,
  "sub": "math.calc",      // 科目.类型
  "diff": "mid",           // low/mid/high
  "q": "15 + 25 = ?",      // 题目
  "a": "40",               // 正确答案
  "opts": ["30", "35", "45"] // 错误选项
}
```

### 科目类型

| 科目 | 类型 | 说明 |
|------|------|------|
| `math` | `calc` / `geo` / `logic` | 算术 / 几何 / 逻辑 |
| `english` | `word` / `grammar` | 单词 / 语法 |
| `chinese` | `poem` / `char` / `idiom` | 古诗 / 汉字 / 成语 |
| `science` | `phy` / `chem` / `bio` / `astro` | 物理 / 化学 / 生物 / 天文 |
| `fun` | `riddle` | 谜语 |

### CSV 导入格式

```csv
Subject.Type,Difficulty,Question,Answer,Opt1,Opt2,Opt3
math.calc,mid,15+25=?,40,30,35,45
english.word,low,Apple的意思是?,苹果,香蕉,梨子,橙子
```

### 题目审核流程

1. 用户导入题目 → 状态为"待审核"
2. 管理员在后台审核 → 通过/拒绝
3. 通过的题目进入正式题库

---

## 🔌 API 接口

### 题库 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/questions` | 获取题目列表 |
| POST | `/api/questions` | 添加/导入题目 |
| DELETE | `/api/questions?id=xxx` | 删除题目 |
| POST | `/api/questions/approve/:id` | 审核通过 |
| POST | `/api/questions/reject/:id` | 审核拒绝 |
| GET | `/api/questions/export` | 导出 CSV |

### 游戏 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/games/list` | 获取游戏列表 |
| POST | `/api/games/:id/approve` | 审核通过游戏 |
| POST | `/api/games/:id/reject` | 审核拒绝游戏 |
| DELETE | `/api/games/:id` | 删除游戏 |

### 配置 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/config` | 获取系统配置 |
| POST | `/api/config` | 保存系统配置 |

### AI Agent API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/generate_idea` | 生成游戏设计文档 |
| POST | `/api/build_game` | 生成游戏代码 |
| POST | `/api/test_agent` | 测试 Agent 连接 |

---

## 📂 目录结构

```
KO-Games/
├── game_server.py          # Python 后端服务器 (主入口)
├── start.sh / start.bat    # 启动脚本
├── index.html              # 游戏中心首页
├── questions.html          # 题库管理页
├── settings.html           # 家长控制页
├── create.html             # 创意中心页
├── admin.html              # 管理后台页
├── README.md               # 项目说明文档
├── START.md                # 快速启动指南
├── PROJECT_REVIEW.md       # 项目设计评审
│
├── common/                 # 🔧 公共资源
│   ├── ko_core.js          # KOCore 核心框架
│   └── ko_core.css         # 公共样式
│
├── assets/                 # 🖼️ 静态资源
│   ├── homepage.png        # 首页截图
│   └── gameplay.png        # 游戏截图
│
├── data/                   # 📊 数据文件
│   ├── question_bank.json  # 题库数据
│   ├── math_questions.csv  # 数学题库模板
│   ├── english_questions.csv # 英语题库模板
│   └── riddle_questions.csv  # 谜语题库模板
│
├── tools/                  # 🛠️ 工具脚本
│   ├── build_center.py     # 游戏索引构建
│   ├── generate_math_csv.py    # 数学题生成器
│   ├── generate_english_csv.py # 英语题生成器
│   └── generate_riddles.py     # 谜语题生成器
│
├── tank/                   # 🎮 游戏：欧文的变形机甲坦克
├── deep_blue/              # 🎮 游戏：深蓝海战
├── star_guardian/          # 🎮 游戏：星际守护者
├── star_collector/         # 🎮 游戏：星星收集者
├── math_journey/           # 🎮 游戏：KK的西游大乱斗
├── kotetris/               # 🎮 游戏：KO俄罗斯方块
├── cat_battle/              # 🎮 游戏：猫猫大作战
├── dragon_battle/          # 🎮 游戏：龙龙大作战
│
└── user_projects/          # 👤 用户创建的游戏
```

---

## 🛠️ 开发流程

1. **创建目录**：新建 `game_name/` 文件夹
2. **撰写创意**：创建 `{game_name}_idea.md`
3. **配置元数据**：创建 `info.json` 和 `thumbnail.svg`
4. **开发游戏**：编写 `{game_name}_game.html`，引入 KOCore
5. **测试**：启动服务器，在游戏中心测试
6. **发布**：运行 `python3 build_center.py` 更新索引

---

## 📝 更新日志

### v2.0.0 (2025-01)
- ✨ 新增 Python 后端服务器
- ✨ 新增题库审核系统
- ✨ 新增游戏进度自动保存
- ✨ 新增 AI Agent 游戏生成
- 🔧 优化 KOCore 答题板 UI
- 🔧 优化技能分组显示

### v1.0.0 (2024-12)
- 🎉 初始版本发布
- 🎮 8 款内置游戏
- 📚 基础题库系统

### v0.2.1 (2025-01)
- ✨ 新增游戏：猫猫大作战
- ✨ 新增游戏：龙龙大作战
- 🔧 优化游戏列表加载

---

## 📄 许可证

MIT License

---

**Made with ❤️ for Kids**
