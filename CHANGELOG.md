# Changelog

All notable changes to KO-Games will be documented in this file.

## [0.2.1] - 2025-01-27

### 🎮 New Games
- **Cat Battle** - 猫猫大作战 - 射击/动作/策略/猫猫
- **Dragon Battle** - 龙龙大作战 - 射击/动作/策略/龙

### 🔧 Improvements
- 优化游戏列表加载性能
- 更新游戏文档

## [0.2.0] - 2025-11-30

### 🎮 Games (6 games)
- **Tank Battle** - 欧文的变形机甲坦克 - 射击/动作/机甲
- **Deep Blue** - 深蓝海战 - 射击/冒险/BOSS战
- **Star Guardian** - 星际守护者 - 射击/飞行/反应
- **Star Collector** - 星星收集者 - 动作/收集/冒险
- **Math Journey** - KK的西游大乱斗 - 动作/西游记/益智
- **KO Tetris** - KO俄罗斯方块 - 益智/经典/自动放置

### ✨ Features
- **KOCore Framework** - 统一的答题助威系统
  - 全局进度管理（关卡、答题数、能量）
  - 答对得分 / 答错扣分机制
  - 三类技能：必杀技、专属增益、通用增益
  - 难度选择：简单(x1) / 中等(x3) / 困难(x6)
  
- **Question Bank** - 多学科题库系统
  - 数学算术题库 (1000+题)
  - 英语词汇题库 (1000+题)
  - 谜语题库 (30+题)
  - CSV 批量导入
  - 题目审核流程
  
- **Parent Controls** - 家长控制功能
  - 学科开关
  - 时间限制
  - 管理员密码保护

- **Admin Console** - 管理后台
  - 题库统计与管理
  - 待审核题目管理
  - 游戏列表管理

### 🏗️ Architecture
- Python HTTP Server (game_server.py)
- Pure HTML/CSS/JavaScript frontend
- LocalStorage for progress persistence
- RESTful API design

### 📁 Project Structure
```
KO-Games/
├── game_server.py      # Backend server
├── common/             # KOCore framework
├── data/               # Question banks & CSV
├── tools/              # Generator scripts
├── assets/             # Screenshots
└── [game_dirs]/        # 8 games
```

## [0.1.0] - 2025-11-29

### Initial Release
- Basic game framework
- Question bank system
- First 3 games

---

## Roadmap

### [0.3.0] - Planned
- [ ] More games
- [ ] Achievement system
- [ ] Multiplayer support
- [ ] Mobile optimization

