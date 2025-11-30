> **Games Built by Children for Children, using AI Tools. Auto playing, make role stronger by answer questions.**

# KO Games 启动指南

## 🚀 快速启动

### 方式一：使用启动脚本（推荐）

**macOS/Linux:**
```bash
cd KO-Games
chmod +x start.sh  # 首次运行需要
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

服务器启动后会自动打开浏览器，访问 http://localhost:8070

## 📋 系统要求

- Python 3.6 或更高版本
- 现代浏览器（Chrome、Firefox、Safari、Edge）
- 无需安装额外依赖包

## 🌐 访问地址

启动服务器后，可以通过以下地址访问：

| 页面 | 地址 | 说明 |
|------|------|------|
| 🎮 游戏中心 | http://localhost:8070/ | 游戏列表和新手指南 |
| 📚 题库管理 | http://localhost:8070/questions.html | 查看、导入、导出题目 |
| 🛡️ 家长控制 | http://localhost:8070/settings.html | 设置题目类型和游戏权限 |
| ✨ 创意中心 | http://localhost:8070/create.html | AI 生成游戏（需登录） |
| ⚙️ 管理后台 | http://localhost:8070/admin.html | 审核题目和游戏 |

## 👤 用户登录

1. 在游戏中心页面，点击右上角的用户头像
2. 输入用户名和密码进行注册/登录
3. 登录后可以使用"创作游戏"功能

## 🔐 管理员登录

访问 http://localhost:8070/admin.html

- **默认用户名**: `admin`
- **默认密码**: `adm123`

管理员功能：
- 审核用户提交的题目
- 审核用户创建的游戏
- 查看题库统计
- 配置 AI Agent 参数

## ⚙️ AI Agent 配置（可选）

如果需要使用 AI Agent 功能（创意中心生成游戏），有两种配置方式：

### 方式一：环境变量

```bash
export OPENAI_API_KEY="your_api_key"
export OPENAI_BASE_URL="http://your-api-server/v1"
export OPENAI_MODEL="your_model_name"
```

### 方式二：管理后台配置

1. 登录管理后台 (admin.html)
2. 切换到"全局配置"标签
3. 在"Agent (LLM) 配置"区域填写：
   - API Key
   - Base URL
   - Model 名称
4. 点击"测试连接"验证配置
5. 点击"保存配置"

## 📚 题库初始化

首次使用建议导入题库：

1. 访问 http://localhost:8070/questions.html
2. 切换到"导入题目"标签
3. 粘贴 CSV 格式的题目数据
4. 点击"开始导入"

**CSV 格式示例：**
```csv
math.calc,mid,15+25=?,40,30,35,45
english.word,low,Apple的意思是?,苹果,香蕉,梨子,橙子
```

也可以使用预置的题库文件：
- `math_questions.csv` - 数学题
- `english_questions.csv` - 英语题
- `riddle_questions.csv` - 谜语题

## 🎮 游戏玩法简介

1. **选择游戏**：在游戏中心点击任意游戏卡片
2. **自动战斗**：游戏角色自动攻击敌人
3. **答题充能**：在屏幕下方答题获取能量
4. **释放技能**：使用能量释放必杀技帮助战斗
5. **挑战 BOSS**：答对 30 题后触发 BOSS 战

## 🛑 停止服务器

在终端中按 `Ctrl+C` 停止服务器。

端口会立即释放，可以立刻重新启动。

## ❓ 常见问题

### 端口被占用

如果提示端口 8070 被占用：

```bash
# macOS/Linux 查看占用进程
lsof -i :8070

# 结束占用进程
kill -9 <PID>
```

### 浏览器缓存问题

如果页面显示异常，尝试：
- 强制刷新：`Ctrl+Shift+R` (Windows) 或 `Cmd+Shift+R` (Mac)
- 清除浏览器缓存

### 题目不显示

1. 检查服务器是否正常运行
2. 检查浏览器控制台是否有错误
3. 尝试重置题库（题库管理页面）

### AI 功能不工作

1. 检查 AI Agent 配置是否正确
2. 确保 API 服务可访问
3. 在管理后台测试连接

## 📝 数据存储位置

- **题库数据**: `data/question_bank.json`
- **系统配置**: `data/config.json`
- **用户创建的游戏**: `user_projects/` 目录

## 🔗 相关链接

- [完整文档](README.md)
- [游戏开发规范](README.md#游戏开发规范)
- [API 接口说明](README.md#api-接口)
