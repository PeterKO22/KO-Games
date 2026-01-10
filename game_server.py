import http.server
import socketserver
import json
import os
import time
import urllib.request
import urllib.parse

PORT = 8070
# Get absolute path to script directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = SCRIPT_DIR
DATA_DIR = os.path.join(ROOT_DIR, "data")
QUESTION_BANK_FILE = os.path.join(DATA_DIR, "question_bank.json")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Load API config from environment or config file
def load_api_config():
    # Try to load from config file first
    config_file = os.path.join(DATA_DIR, "config.json")
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                if 'agent' in config:
                    agent = config['agent']
                    api_key = agent.get('apiKey') or os.environ.get('OPENAI_API_KEY', 'sk')
                    base_url = agent.get('baseUrl') or os.environ.get('OPENAI_BASE_URL', 'http://192.168.1.14:3001/v1')
                    model = agent.get('model') or os.environ.get('OPENAI_MODEL', 'codingLLM')
                    return api_key, base_url, model
        except Exception as e:
            print(f"Error loading agent config: {e}")
    
    # Fallback to environment variables
    api_key = os.environ.get('OPENAI_API_KEY', 'sk')
    base_url = os.environ.get('OPENAI_BASE_URL', 'http://192.168.1.14:3001/v1')
    model = os.environ.get('OPENAI_MODEL', 'codingLLM')
    return api_key, base_url, model

class KOGameHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Python 3.7+ supports directory parameter
        if hasattr(http.server.SimpleHTTPRequestHandler, '__init__'):
            try:
                super().__init__(*args, directory=ROOT_DIR, **kwargs)
            except TypeError:
                # Fallback for older Python versions
                super().__init__(*args, **kwargs)
        else:
            super().__init__(*args, **kwargs)
    
    def translate_path(self, path):
        """Translate URL path to file system path"""
        # Remove query string
        path = path.split('?')[0]
        path = path.split('#')[0]
        
        # Default to index.html for root
        if path == '/' or path == '':
            path = '/index.html'
        
        # Remove leading slash and map to file system
        path = path.lstrip('/')
        if not path:
            path = 'index.html'
        
        # Security: prevent directory traversal
        import os
        full_path = os.path.join(ROOT_DIR, path)
        # Normalize path to prevent .. attacks
        full_path = os.path.normpath(full_path)
        root_path = os.path.normpath(ROOT_DIR)
        
        # Ensure the resolved path is within ROOT_DIR
        try:
            # Use realpath to resolve symlinks and get absolute path
            full_path_real = os.path.realpath(full_path)
            root_path_real = os.path.realpath(root_path)
            
            if not full_path_real.startswith(root_path_real):
                print(f"Security check failed: {full_path_real} not in {root_path_real}")
                return None
        except Exception as e:
            print(f"Path resolution error: {e}")
            return None
        
        return full_path
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests - serve static files or API"""
        # Extract path without query string for routing
        path_without_query = self.path.split('?')[0]
        
        if path_without_query == '/api/questions':
            self.handle_questions_get()
            return
        elif path_without_query == '/api/questions/export':
            self.handle_questions_export()
            return
        elif path_without_query == '/api/games/list':
            self.handle_games_list()
            return
        elif path_without_query == '/api/config':
            self.handle_config_get()
            return
        elif path_without_query.startswith('/api/questions/'):
            # Handle question actions: approve, reject, hide, unhide
            parts = path_without_query.split('/')
            if len(parts) >= 4:
                action = parts[3]
                question_id = parts[4] if len(parts) > 4 else None
                if action in ['approve', 'reject', 'hide', 'unhide']:
                    self.handle_question_action(action, question_id)
                    return
        elif path_without_query == '/api/test_agent':
            # This will be handled by POST
            self.send_error(405)
            return
        elif path_without_query.startswith('/api/'):
            self.send_error(404)
            return
        elif path_without_query == '/favicon.ico':
            # Return 204 No Content for favicon requests to avoid 404 errors
            self.send_response(204)
            self.end_headers()
            return
        
        # Translate path
        file_path = self.translate_path(self.path)
        if file_path is None:
            self.send_error(403, "Forbidden")
            return
        
        # Debug: print path for troubleshooting
        # print(f"DEBUG: Request path: {self.path}, Translated: {file_path}")
        
        # Check if file exists
        import os
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            self.send_error(404, "File not found")
            return
        
        # Serve the file
        try:
            # Read file content
            if file_path.endswith(('.html', '.css', '.js', '.json', '.svg')):
                # Text files: read as UTF-8
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().encode('utf-8')
            else:
                # Binary files: read as binary
                with open(file_path, 'rb') as f:
                    content = f.read()
            
            # Determine content type
            if file_path.endswith('.html'):
                content_type = 'text/html; charset=utf-8'
            elif file_path.endswith('.css'):
                content_type = 'text/css; charset=utf-8'
            elif file_path.endswith('.js'):
                content_type = 'application/javascript; charset=utf-8'
            elif file_path.endswith('.json'):
                content_type = 'application/json; charset=utf-8'
            elif file_path.endswith('.svg'):
                content_type = 'image/svg+xml; charset=utf-8'
            elif file_path.endswith('.png'):
                content_type = 'image/png'
            elif file_path.endswith('.jpg') or file_path.endswith('.jpeg'):
                content_type = 'image/jpeg'
            else:
                content_type = 'application/octet-stream'
            
            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.send_header('Content-length', str(len(content)))
            # Add CORS headers for static files
            self.send_header('Access-Control-Allow-Origin', '*')
            # Add cache control for JS and CSS files to prevent stale cache
            if file_path.endswith('.js') or file_path.endswith('.css'):
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                self.send_header('Pragma', 'no-cache')
                self.send_header('Expires', '0')
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f"Server error: {str(e)}")
    
    def end_headers(self):
        """Add CORS headers to all responses"""
        # Add CORS header if not already present
        if not hasattr(self, '_cors_header_sent'):
            self.send_header('Access-Control-Allow-Origin', '*')
            self._cors_header_sent = True
        super().end_headers()
    
    def do_POST(self):
        if self.path == '/api/generate_idea':
            self.handle_generate_idea()
        elif self.path == '/api/build_game':
            self.handle_build_game()
        elif self.path == '/api/questions':
            self.handle_questions_post()
        elif self.path == '/api/config':
            self.handle_config_post()
        elif self.path == '/api/test_agent':
            self.handle_test_agent()
        elif self.path.startswith('/api/games/') and self.path.endswith('/approve'):
            game_id = self.path.split('/')[-2]
            self.handle_game_approve(game_id)
        elif self.path.startswith('/api/games/') and self.path.endswith('/reject'):
            game_id = self.path.split('/')[-2]
            self.handle_game_reject(game_id)
        else:
            self.send_error(404)
    
    def do_DELETE(self):
        if self.path.startswith('/api/questions'):
            self.handle_questions_delete()
        elif self.path.startswith('/api/games/'):
            self.handle_game_delete()
        else:
            self.send_error(404)
    
    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def call_llm(self, prompt, system_prompt=None):
        """Call LLM API (OpenAI-compatible)"""
        api_key, base_url, model = load_api_config()
        
        if not api_key:
            # Fallback to mock if no API key
            return None
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            req = urllib.request.Request(
                f"{base_url}/chat/completions",
                data=json.dumps(data).encode('utf-8'),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result.get('choices', [{}])[0].get('message', {}).get('content', '')
        except Exception as e:
            print(f"LLM API Error: {e}")
            return None

    def handle_generate_idea(self):
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        data = json.loads(post_body)
        user_idea = data.get('idea', '')

        # System prompt for game design
        system_prompt = """你是一位专业的儿童游戏设计师，专门为5-12岁的小朋友设计教育类游戏。
你需要根据小朋友的创意，生成一份详细、专业、符合KO Games开发规范的游戏设计文档。

KO Games规范要求：
1. 所有游戏必须使用KO Cheer Pad（答题板）系统
2. 游戏采用"自动战斗，答题助威"的设计理念
3. 玩家角色具备基本AI（自动索敌、射击、躲避）
4. 玩家通过答题积攒能量，使用能量释放必杀技
5. 每10题暂停充电，每30题触发BOSS战
6. 支持难度选择（简单x1/中等x3/困难x6）
7. 必杀技和增益使用SVG图标表示

设计文档应包含：
- 核心创意（详细描述游戏玩法）
- 角色设定（主角、敌人、BOSS）
- 关卡设计（至少3个关卡，符合30题->BOSS的节奏）
- 必杀技设计（至少2-3个，消耗能量不同）
- 视觉风格（适合5-12岁儿童）
- 教育目标（锻炼哪些能力）

请用中文输出，格式为Markdown。"""

        user_prompt = f"""小朋友的游戏创意是："{user_idea}"

请根据这个创意，生成一份完整的游戏设计文档。要求：
1. 详细描述游戏的核心玩法和趣味点
2. 设计符合KO Games规范的角色、关卡、必杀技
3. 确保游戏适合5-12岁儿童，寓教于乐
4. 文档格式参考以下示例：

# [游戏名称]

## 核心创意
[详细描述游戏的核心玩法和趣味点，如何与答题结合]

## 角色设定
### 主角
- [主角名称]：[描述、能力、初始属性]

### 敌人
- [敌人类型1]：[描述、行为模式]
- [敌人类型2]：[描述、行为模式]

### BOSS
- [BOSS名称]：[描述、特殊能力、出现时机]

## 关卡设计
### 第一关：入门
- 敌人类型：[类型]
- 题目类型：[数学/英语/科学等]
- 难度：简单
- 目标：答对10题

### 第二关：挑战
- 敌人类型：[类型]
- 题目类型：[类型]
- 难度：中等
- 目标：答对20题

### 第三关：BOSS战
- BOSS：[名称]
- 题目类型：[类型]
- 难度：困难
- 目标：答对30题后触发BOSS

## 必杀技设计
1. **[必杀技1名称]**（消耗X能量）
   - 效果：[详细描述]
   - SVG图标建议：[描述图标样式]

2. **[必杀技2名称]**（消耗Y能量）
   - 效果：[详细描述]
   - SVG图标建议：[描述图标样式]

## 视觉风格
[描述游戏的视觉风格、色彩、动画效果等]

## 教育目标
[说明游戏能锻炼哪些能力，如数学运算、反应速度、专注力等]

请开始生成设计文档："""

        # Try to call LLM
        generated_doc = self.call_llm(user_prompt, system_prompt)
        
        # Fallback to enhanced mock if API fails
        if not generated_doc:
            generated_doc = f"""# {user_idea[:20]}...

## 核心创意
基于小朋友的创意"{user_idea}"，设计一款结合答题与战斗的趣味游戏。

### 游戏玩法
- 玩家控制角色自动战斗，通过答题积攒能量
- 答对题目获得能量，使用能量释放必杀技
- 每10题进入充电时间，每30题触发BOSS战

## 角色设定
### 主角
- **角色名称**：待定
- **初始HP**：10
- **初始攻击力**：1
- **特殊能力**：自动索敌、自动射击

### 敌人
- **小怪1**：移动缓慢，攻击力1
- **小怪2**：移动快速，攻击力2

### BOSS
- **最终BOSS**：血量50，攻击力3，每30题后出现

## 关卡设计
### 第一关：入门训练
- 敌人：小怪1（3-5只）
- 题目类型：数学-算术（简单难度）
- 目标：答对10题

### 第二关：进阶挑战
- 敌人：小怪2（5-8只）
- 题目类型：数学-算术（中等难度）
- 目标：答对20题

### 第三关：BOSS决战
- BOSS：最终BOSS
- 题目类型：数学-算术（困难难度）
- 目标：答对30题后触发BOSS战

## 必杀技设计
1. **能量爆发**（消耗3能量）
   - 效果：对屏幕内所有敌人造成5点伤害
   - SVG图标：⚡闪电图标

2. **护盾防御**（消耗4能量）
   - 效果：5秒内免疫所有伤害
   - SVG图标：🛡️盾牌图标

3. **超级攻击**（消耗5能量）
   - 效果：对单个目标造成10点伤害
   - SVG图标：💥爆炸图标

## 视觉风格
- 色彩：明亮、鲜艳，适合儿童
- 动画：流畅的攻击、受伤、胜利动画
- UI：简洁明了，使用SVG图标

## 教育目标
- 锻炼数学运算能力（加减乘除）
- 提升反应速度和专注力
- 培养策略思维（能量管理）

---
*注：这是初步设计，请根据实际需求调整细节。*"""
        
        response = {'doc': generated_doc}
        self.send_json(response)

    def handle_build_game(self):
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        data = json.loads(post_body)
        doc = data.get('doc', '')
        username = data.get('user', 'guest')
        
        # 1. Create Directory
        game_id = f"user_game_{int(time.time())}"
        game_dir = os.path.join(ROOT_DIR, 'user_projects', username, game_id)
        os.makedirs(game_dir, exist_ok=True)
        
        # 2. Save idea document
        with open(os.path.join(game_dir, 'idea.md'), 'w', encoding='utf-8') as f:
            f.write(doc)
        
        # 3. Generate game code using LLM
        html_code = self.generate_game_code(doc, game_id)
        
        # 4. Validate and fix code
        html_code = self.validate_and_fix_code(html_code)
        
        with open(os.path.join(game_dir, 'game.html'), 'w', encoding='utf-8') as f:
            f.write(html_code)
        
        # 5. Generate info.json and thumbnail.svg (basic)
        info_json = {
            "id": game_id,
            "title": doc.split('\n')[0].replace('#', '').strip()[:30],
            "description": "用户创作的游戏",
            "tags": ["用户创作"],
            "author": username,
            "entry": f"user_projects/{username}/{game_id}/game.html",
            "date": time.strftime("%Y-%m-%d")
        }
        with open(os.path.join(game_dir, 'info.json'), 'w', encoding='utf-8') as f:
            json.dump(info_json, f, ensure_ascii=False, indent=2)
        
        # Simple SVG thumbnail
        svg_thumb = f'''<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <rect width="200" height="200" fill="#1a1a2e"/>
  <text x="100" y="100" font-size="24" fill="#e94560" text-anchor="middle" font-family="Arial">{info_json["title"][:10]}</text>
</svg>'''
        with open(os.path.join(game_dir, 'thumbnail.svg'), 'w', encoding='utf-8') as f:
            f.write(svg_thumb)
            
        # 6. Return path
        response = {'url': f'user_projects/{username}/{game_id}/game.html'}
        self.send_json(response)
    
    def validate_and_fix_code(self, html_code):
        """Validate and fix common code issues"""
        if not html_code:
            return html_code
        
        # Fix: ko.init() -> KOCore.init()
        html_code = html_code.replace('ko.init(', 'KOCore.init(')
        html_code = html_code.replace('ko.', 'KOCore.')
        
        # Ensure KOCore script is included
        if '<script src="../common/ko_core.js"></script>' not in html_code:
            # Try to add it before closing </head> or before first <script>
            if '</head>' in html_code:
                html_code = html_code.replace('</head>', 
                    '<script src="../common/ko_core.js"></script>\n</head>')
            elif '<script' in html_code:
                html_code = html_code.replace('<script', 
                    '<script src="../common/ko_core.js"></script>\n<script', 1)
        
        # Remove markdown code blocks if present
        html_code = html_code.replace('```html', '').replace('```', '')
        
        return html_code
    
    def generate_game_code(self, idea_doc, game_id):
        """Generate game HTML code using LLM"""
        system_prompt = """你是一位专业的游戏开发工程师，专门为KO Games平台开发HTML5游戏。
你需要根据游戏设计文档，生成完整的HTML游戏代码。

**重要要求**：
1. **必须使用 KOCore.init() 而不是 ko.init()**
2. 引入路径：`<script src="../common/ko_core.js"></script>`
3. 实现自动战斗系统（角色AI自动移动、射击、躲避）
4. 实现必杀技系统（使用gameConfig.boosts配置，包含id、name、cost、icon）
5. 实现关卡系统（符合30题->BOSS的节奏）
6. 使用Canvas或DOM渲染游戏画面
7. 代码要完整、可运行、有注释

**代码结构模板**：
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>游戏名称</title>
    <script src="../common/ko_core.js"></script>
</head>
<body>
<script>
    // 游戏状态和实体
    let canvas, ctx;
    let gameState = 'idle';
    let player = { x: 200, y: 300, hp: 10, maxHp: 10 };
    let enemies = [];
    
    // 必杀技图标（SVG格式）
    const ICONS = {
        skill1: `<svg viewBox="0 0 24 24">...</svg>`,
        skill2: `<svg viewBox="0 0 24 24">...</svg>`
    };
    
    // 初始化KOCore（必须使用KOCore.init）
    KOCore.init({
        boosts: [
            { id: 'skill1', name: '技能名', cost: 3, icon: ICONS.skill1 },
            { id: 'skill2', name: '技能名', cost: 5, icon: ICONS.skill2 }
        ],
        onInit: (container) => {
            // 创建canvas或DOM元素
            canvas = document.createElement('canvas');
            container.appendChild(canvas);
            ctx = canvas.getContext('2d');
            // 设置尺寸
            const resize = () => {
                canvas.width = container.clientWidth;
                canvas.height = container.clientHeight;
            };
            window.addEventListener('resize', resize);
            resize();
            // 启动游戏循环
            loop();
        },
        onStart: () => { gameState = 'playing'; spawnEnemy(); },
        onPause: () => { gameState = 'paused'; },
        onResume: () => { gameState = 'playing'; },
        onBossWarning: () => { spawnBoss(); },
        onLevelStart: (lvl) => { initGame(lvl); },
        onBoostTrigger: (id) => {
            if(id === 'skill1') { /* 技能1效果 */ }
            if(id === 'skill2') { /* 技能2效果 */ }
        },
        onAnswerCorrect: () => {
            // 答对题目时的效果
            attackNearest();
        }
    });
    
    // 游戏循环
    function loop() {
        requestAnimationFrame(loop);
        if(gameState !== 'playing') return;
        
        // 更新游戏逻辑
        updateEnemies();
        updatePlayer();
        
        // 渲染
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        drawPlayer();
        drawEnemies();
    }
    
    // 自动战斗AI
    function updateEnemies() {
        enemies.forEach(e => {
            // AI逻辑：自动移动、攻击
            if(e.x < player.x) e.x += 1;
            else e.x -= 1;
        });
    }
    
    function spawnEnemy() { /* 生成敌人 */ }
    function spawnBoss() { /* 生成BOSS */ }
</script>
</body>
</html>
```

**关键点**：
- 必须使用 `KOCore.init()` 而不是 `ko.init()`
- boosts数组中的每个技能必须有id、name、cost、icon字段
- 实现自动战斗AI（敌人自动移动、攻击）
- 实现所有必需的回调函数"""

        user_prompt = f"""请根据以下游戏设计文档，生成完整的HTML游戏代码：

{idea_doc}

游戏ID: {game_id}

**严格按照以下要求生成代码**：
1. 使用 `KOCore.init()` 初始化（不要使用ko.init）
2. 引入路径：`<script src="../common/ko_core.js"></script>`
3. 根据设计文档中的必杀技设计，创建boosts数组，每个技能包含id、name、cost、icon（SVG格式）
4. 实现自动战斗系统：敌人自动移动、攻击玩家
5. 实现所有必需的回调：onInit、onStart、onPause、onResume、onBossWarning、onLevelStart、onBoostTrigger、onAnswerCorrect
6. 使用Canvas渲染游戏画面
7. 代码要完整、可运行，不要包含markdown代码块标记

直接输出完整的HTML代码："""

        # Try to call LLM
        html_code = self.call_llm(user_prompt, system_prompt)
        
        # Fallback to template if API fails
        if not html_code or len(html_code) < 100:
            html_code = self.mock_generate_html(game_id)
        
        return html_code

    # --- Question Bank API ---
    def load_question_bank(self):
        """Load question bank from file"""
        if os.path.exists(QUESTION_BANK_FILE):
            try:
                with open(QUESTION_BANK_FILE, 'r', encoding='utf-8') as f:
                    questions = json.load(f)
                    # Migrate: add status field to questions without it
                    needs_save = False
                    for q in questions:
                        if 'status' not in q:
                            # If question has author field and it's not 'system', treat as imported (pending)
                            # Otherwise, treat as legacy system question (approved)
                            if q.get('author') and q.get('author') not in ['system', None]:
                                q['status'] = 'pending'
                            else:
                                q['status'] = 'approved'
                                q['author'] = 'system'
                            if 'hidden' not in q:
                                q['hidden'] = False
                            needs_save = True
                    # Save migrated data if needed
                    if needs_save:
                        self.save_question_bank(questions)
                    return questions
            except Exception as e:
                print(f"Error loading question bank: {e}")
                return []
        
        # If file doesn't exist, initialize with default questions
        default_questions = [
            {'id': 'q_1', 'sub': 'math.calc', 'diff': 'low', 'q': '5 + 3 = ?', 'a': '8', 'opts': ['6', '7', '9'], 'status': 'approved', 'author': 'system', 'hidden': False},
            {'id': 'q_2', 'sub': 'math.calc', 'diff': 'mid', 'q': '12 × 3 = ?', 'a': '36', 'opts': ['30', '32', '38'], 'status': 'approved', 'author': 'system', 'hidden': False},
            {'id': 'q_3', 'sub': 'english.word', 'diff': 'low', 'q': 'Apple 的意思是?', 'a': '苹果', 'opts': ['香蕉', '梨子', '橙子'], 'status': 'approved', 'author': 'system', 'hidden': False},
            {'id': 'q_4', 'sub': 'english.grammar', 'diff': 'mid', 'q': '"Run" 的过去式是?', 'a': 'Ran', 'opts': ['Runned', 'Running', 'Runs'], 'status': 'approved', 'author': 'system', 'hidden': False},
            {'id': 'q_5', 'sub': 'chinese.poem', 'diff': 'low', 'q': '"床前明月光"的下一句?', 'a': '疑是地上霜', 'opts': ['低头思故乡', '举头望明月', '红掌拨清波'], 'status': 'approved', 'author': 'system', 'hidden': False},
            {'id': 'q_6', 'sub': 'science.chem', 'diff': 'mid', 'q': '水的化学式是?', 'a': 'H₂O', 'opts': ['CO₂', 'O₂', 'NaCl'], 'status': 'approved', 'author': 'system', 'hidden': False}
        ]
        
        # Save default questions
        if self.save_question_bank(default_questions):
            print(f"Initialized question bank with {len(default_questions)} default questions")
        
        return default_questions
    
    def save_question_bank(self, questions):
        """Save question bank to file"""
        try:
            with open(QUESTION_BANK_FILE, 'w', encoding='utf-8') as f:
                json.dump(questions, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error saving question bank: {e}")
            return False
    
    def handle_questions_get(self):
        """GET /api/questions - Get all questions"""
        # Parse query string for filters
        from urllib.parse import urlparse, parse_qs
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        
        show_all = query.get('all', [None])[0] == 'true'  # Admin can see all
        show_pending = query.get('pending', [None])[0] == 'true'  # Show pending questions
        
        questions = self.load_question_bank()
        
        # Filter based on user role
        if not show_all:
            # Regular users: only see approved and not hidden questions
            questions = [q for q in questions if q.get('status') == 'approved' and not q.get('hidden', False)]
        elif show_pending:
            # Admin viewing pending: show only pending
            questions = [q for q in questions if q.get('status') == 'pending']
        
        self.send_json({'questions': questions, 'count': len(questions)})
    
    def handle_questions_post(self):
        """POST /api/questions - Add/Import questions"""
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        data = json.loads(post_body)
        
        action = data.get('action', 'add')  # 'add', 'import', 'reset', 'replace'
        
        questions = self.load_question_bank()
        
        if action == 'import':
            # Import questions from CSV data
            csv_data = data.get('csv', '')
            new_questions = self.parse_csv_questions(csv_data)
            # Check autoApprove config
            config = self.load_config()
            auto_approve = config.get('autoApprove', False)
            # Set status based on autoApprove config
            for q in new_questions:
                if 'status' not in q:
                    q['status'] = 'approved' if auto_approve else 'pending'
                    q['author'] = data.get('author', 'anonymous')
            questions.extend(new_questions)
        elif action == 'add':
            # Add single question
            question = data.get('question')
            if question:
                questions.append(question)
        elif action == 'reset':
            # Reset to default
            questions = data.get('default_questions', [])
        elif action == 'replace':
            # Replace all questions
            questions = data.get('questions', [])
        
        if self.save_question_bank(questions):
            self.send_json({'success': True, 'count': len(questions)})
        else:
            self.send_response(500)
            self.send_json({'success': False, 'error': 'Failed to save'})
    
    def handle_questions_delete(self):
        """DELETE /api/questions - Delete questions"""
        # Parse query string or body
        from urllib.parse import urlparse, parse_qs
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        
        # Try to get from query string first
        subject = query.get('subject', [None])[0]
        qtype = query.get('type', [None])[0]
        difficulty = query.get('difficulty', [None])[0]
        question_id = query.get('id', [None])[0]
        
        # If not in query, try body
        if not any([subject, question_id]):
            content_len = int(self.headers.get('Content-Length', 0))
            if content_len > 0:
                post_body = self.rfile.read(content_len)
                data = json.loads(post_body)
                subject = data.get('subject', subject)
                qtype = data.get('type', qtype)
                difficulty = data.get('difficulty', difficulty)
                question_id = data.get('id', question_id)
        
        questions = self.load_question_bank()
        original_count = len(questions)
        
        if question_id:
            # Delete by ID
            questions = [q for q in questions if str(q.get('id')) != str(question_id)]
        elif subject or difficulty:
            # Delete by filter
            def should_delete(q):
                if subject and subject != 'all':
                    q_sub = q.get('sub', '')
                    if qtype and qtype != 'all':
                        target = f"{subject}.{qtype}"
                        if q_sub != target:
                            return False
                    else:
                        if not (q_sub == subject or q_sub.startswith(subject + '.')):
                            return False
                if difficulty and difficulty != 'all':
                    if q.get('diff') != difficulty:
                        return False
                return True
            
            questions = [q for q in questions if not should_delete(q)]
        else:
            # Delete all
            questions = []
        
        if self.save_question_bank(questions):
            deleted = original_count - len(questions)
            self.send_json({'success': True, 'deleted': deleted, 'count': len(questions)})
        else:
            self.send_response(500)
            self.send_json({'success': False, 'error': 'Failed to save'})
    
    def handle_questions_export(self):
        """GET /api/questions/export - Export questions as CSV"""
        questions = self.load_question_bank()
        
        # Generate CSV
        csv_lines = ['Subject,Difficulty,Question,Answer,Opt1,Opt2,Opt3']
        for q in questions:
            opts = q.get('opts', [])
            opts_str = ','.join([f'"{o}"' for o in opts[:3]])
            csv_lines.append(f'"{q.get("sub", "")}","{q.get("diff", "")}","{q.get("q", "")}","{q.get("a", "")}",{opts_str}')
        
        csv_content = '\n'.join(csv_lines)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/csv; charset=utf-8')
        self.send_header('Content-Disposition', 'attachment; filename="question_bank.csv"')
        self.end_headers()
        self.wfile.write(csv_content.encode('utf-8'))
    
    def parse_csv_questions(self, csv_data):
        """Parse CSV data into question objects"""
        import csv as csv_module
        import io
        
        questions = []
        lines = csv_data.strip().split('\n')
        
        for i, line in enumerate(lines):
            if i == 0 and ('Subject' in line or 'subject' in line.lower()):
                continue  # Skip header
            
            if not line.strip():
                continue
            
            # Parse CSV line (handle quoted fields)
            try:
                reader = csv_module.reader(io.StringIO(line))
                row = next(reader)
                if len(row) >= 4:
                    sub = row[0].strip()
                    diff = row[1].strip()
                    q_text = row[2].strip()
                    ans = row[3].strip()
                    opts = [o.strip() for o in row[4:7] if o.strip()]
                    
                    if sub and diff and q_text and ans:
                        questions.append({
                            'id': f'q_{int(time.time() * 1000) + i}',
                            'sub': sub,
                            'diff': diff,
                            'q': q_text,
                            'a': ans,
                            'opts': opts[:3],  # Ensure max 3 options
                            'status': 'pending',  # New questions need approval
                            'author': 'anonymous',
                            'hidden': False
                        })
            except Exception as e:
                print(f"Error parsing CSV line {i+1}: {e}")
                continue
        
        return questions
    
    # --- Games Management API ---
    def handle_games_list(self):
        """GET /api/games/list - List all games"""
        games = []
        
        # Scan official games
        games_dir = ROOT_DIR
        try:
            for item in os.listdir(games_dir):
                item_path = os.path.join(games_dir, item)
                exclude_dirs = ['common', 'data', 'user_projects', 'tools', 'assets', '__pycache__']
                if os.path.isdir(item_path) and not item.startswith('.') and item not in exclude_dirs:
                    info_file = os.path.join(item_path, 'info.json')
                    if os.path.exists(info_file):
                        try:
                            with open(info_file, 'r', encoding='utf-8') as f:
                                game_info = json.load(f)
                                # Ensure required fields
                                if 'id' not in game_info:
                                    game_info['id'] = item
                                if 'title' not in game_info:
                                    game_info['title'] = item
                                entry_file = game_info.get('entry', f'{item}_game.html')
                                game_info['path'] = f'{item}/{entry_file}'
                                
                                # Verify game entry file exists
                                entry_path = os.path.join(item_path, entry_file)
                                if not os.path.exists(entry_path):
                                    print(f"Game entry file not found for {item}: {entry_path}")
                                    continue  # Skip this game if entry file doesn't exist
                                
                                game_info['status'] = 'approved'
                                game_info['author'] = game_info.get('author', 'KO Team')
                                game_info['date'] = game_info.get('date', 'N/A')
                                games.append(game_info)
                        except Exception as e:
                            print(f"Error loading game {item}: {e}")
        except Exception as e:
            print(f"Error scanning games directory: {e}")
        
        # Scan user projects
        user_projects_dir = os.path.join(ROOT_DIR, 'user_projects')
        if os.path.exists(user_projects_dir):
            for username in os.listdir(user_projects_dir):
                user_dir = os.path.join(user_projects_dir, username)
                if os.path.isdir(user_dir):
                    for game_id in os.listdir(user_dir):
                        game_dir = os.path.join(user_dir, game_id)
                        info_file = os.path.join(game_dir, 'info.json')
                        if os.path.exists(info_file):
                            try:
                                with open(info_file, 'r', encoding='utf-8') as f:
                                    game_info = json.load(f)
                                    entry_file = game_info.get('entry', 'game.html')
                                    game_info['path'] = f'user_projects/{username}/{game_id}/{entry_file}'
                                    
                                    # Verify game entry file exists
                                    entry_path = os.path.join(game_dir, entry_file)
                                    if not os.path.exists(entry_path):
                                        print(f"User game entry file not found: {entry_path}")
                                        continue  # Skip this game if entry file doesn't exist
                                    
                                    # Check approval status
                                    approval_file = os.path.join(game_dir, '.approved')
                                    game_info['status'] = 'approved' if os.path.exists(approval_file) else 'pending'
                                    games.append(game_info)
                            except Exception as e:
                                print(f"Error loading user game {game_id}: {e}")
        
        self.send_json({'games': games, 'count': len(games)})
    
    def handle_game_delete(self):
        """DELETE /api/games/{game_id} - Delete a game"""
        # Extract game_id from path like /api/games/user_game_123456
        parts = self.path.split('/')
        if len(parts) >= 4:
            game_id = parts[3]
        else:
            self.send_response(400)
            self.send_json({'success': False, 'error': 'Invalid game ID'})
            return
        
        # Find and delete game directory
        games_dir = ROOT_DIR
        deleted = False
        
        # Check official games
        for item in os.listdir(games_dir):
            item_path = os.path.join(games_dir, item)
            if os.path.isdir(item_path):
                info_file = os.path.join(item_path, 'info.json')
                if os.path.exists(info_file):
                    try:
                        with open(info_file, 'r', encoding='utf-8') as f:
                            game_info = json.load(f)
                            if game_info.get('id') == game_id:
                                import shutil
                                shutil.rmtree(item_path)
                                deleted = True
                                break
                    except Exception as e:
                        print(f"Error deleting game {item}: {e}")
        
        # Check user projects
        if not deleted:
            user_projects_dir = os.path.join(ROOT_DIR, 'user_projects')
            if os.path.exists(user_projects_dir):
                for username in os.listdir(user_projects_dir):
                    user_dir = os.path.join(user_projects_dir, username)
                    if os.path.isdir(user_dir):
                        for game_folder in os.listdir(user_dir):
                            game_dir = os.path.join(user_dir, game_folder)
                            info_file = os.path.join(game_dir, 'info.json')
                            if os.path.exists(info_file):
                                try:
                                    with open(info_file, 'r', encoding='utf-8') as f:
                                        game_info = json.load(f)
                                        if game_info.get('id') == game_id:
                                            import shutil
                                            shutil.rmtree(game_dir)
                                            deleted = True
                                            break
                                except Exception as e:
                                    print(f"Error deleting user game {game_folder}: {e}")
                    if deleted:
                        break
        
        if deleted:
            self.send_json({'success': True, 'message': 'Game deleted'})
        else:
            self.send_response(404)
            self.send_json({'success': False, 'error': 'Game not found'})
    
    def handle_game_approve(self, game_id):
        """POST /api/games/{game_id}/approve - Approve a game"""
        # Find game directory
        user_projects_dir = os.path.join(ROOT_DIR, 'user_projects')
        approved = False
        
        if os.path.exists(user_projects_dir):
            for username in os.listdir(user_projects_dir):
                user_dir = os.path.join(user_projects_dir, username)
                if os.path.isdir(user_dir):
                    for game_folder in os.listdir(user_dir):
                        game_dir = os.path.join(user_dir, game_folder)
                        info_file = os.path.join(game_dir, 'info.json')
                        if os.path.exists(info_file):
                            try:
                                with open(info_file, 'r', encoding='utf-8') as f:
                                    game_info = json.load(f)
                                    if game_info.get('id') == game_id:
                                        # Create approval marker
                                        approval_file = os.path.join(game_dir, '.approved')
                                        with open(approval_file, 'w') as f:
                                            f.write('approved')
                                        approved = True
                                        break
                            except Exception as e:
                                print(f"Error approving game {game_folder}: {e}")
                    if approved:
                        break
        
        if approved:
            self.send_json({'success': True, 'message': 'Game approved'})
        else:
            self.send_response(404)
            self.send_json({'success': False, 'error': 'Game not found'})
    
    def handle_game_reject(self, game_id):
        """POST /api/games/{game_id}/reject - Reject a game"""
        # Reject = delete for now
        self.handle_game_delete()
    
    # --- Config API ---
    CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
    
    def load_config(self):
        """Load global config"""
        default_config = {
            'maintenanceMode': False,
            'allowUserCreation': True,
            'autoApprove': False,
            'agent': {
                'apiKey': os.environ.get('OPENAI_API_KEY', 'sk'),
                'baseUrl': os.environ.get('OPENAI_BASE_URL', 'http://192.168.1.14:3001/v1'),
                'model': os.environ.get('OPENAI_MODEL', 'codingLLM'),
                'temperature': 0.7,
                'maxTokens': 2000
            }
        }
        
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Merge agent config
                    if 'agent' in config:
                        default_config['agent'] = {**default_config['agent'], **config['agent']}
                    # Merge other config
                    for key in ['maintenanceMode', 'allowUserCreation', 'autoApprove']:
                        if key in config:
                            default_config[key] = config[key]
                    return default_config
            except Exception as e:
                print(f"Error loading config: {e}")
        
        return default_config
    
    def save_config(self, config):
        """Save global config"""
        try:
            with open(self.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def handle_config_get(self):
        """GET /api/config - Get global config"""
        config = self.load_config()
        self.send_json(config)
    
    def handle_config_post(self):
        """POST /api/config - Update global config"""
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        data = json.loads(post_body)
        
        if self.save_config(data):
            self.send_json({'success': True})
        else:
            self.send_response(500)
            self.send_json({'success': False, 'error': 'Failed to save'})
    
    def handle_test_agent(self):
        """POST /api/test_agent - Test Agent connection"""
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        data = json.loads(post_body)
        
        api_key = data.get('apiKey', '')
        base_url = data.get('baseUrl', '')
        model = data.get('model', '')
        
        if not api_key or not base_url or not model:
            self.send_json({'success': False, 'error': 'Missing required parameters'})
            return
        
        # Try a simple test call
        try:
            messages = [{"role": "user", "content": "Hello"}]
            test_data = {
                "model": model,
                "messages": messages,
                "max_tokens": 10
            }
            
            req = urllib.request.Request(
                f"{base_url}/chat/completions",
                data=json.dumps(test_data).encode('utf-8'),
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {api_key}'
                }
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                self.send_json({'success': True, 'message': 'Connection successful'})
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            try:
                error_data = json.loads(error_body)
                error_msg = error_data.get('error', {}).get('message', str(e))
            except:
                error_msg = str(e)
            self.send_json({'success': False, 'error': f'HTTP {e.code}: {error_msg}'})
        except Exception as e:
            self.send_json({'success': False, 'error': str(e)})

    def mock_generate_html(self, game_id):
        return f"""<!DOCTYPE html>
<html>
<head>
    <title>User Game</title>
    <script src="../../../common/ko_core.js"></script>
</head>
<body>
    <script>
    KOCore.init({{
        onInit: (c) => c.innerHTML = '<h1 style="color:white;text-align:center;margin-top:20%;">User Game {game_id} Created!</h1>'
    }});
    </script>
</body>
</html>"""


# Custom TCPServer with SO_REUSEADDR enabled for faster port reuse
class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    import webbrowser
    import threading
    
    print("=" * 60)
    print("🎮 KO Games Server")
    print("=" * 60)
    print(f"📡 Server starting on http://localhost:{PORT}")
    print(f"🌐 Game Center: http://localhost:{PORT}/index.html")
    print(f"✨ Creative Center: http://localhost:{PORT}/create.html")
    print(f"📚 Question Bank: http://localhost:{PORT}/questions.html")
    print(f"🛡️  Parent Settings: http://localhost:{PORT}/settings.html")
    print(f"⚙️  Admin Console: http://localhost:{PORT}/admin.html")
    print("=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    # Open browser after 1 second
    def open_browser():
        import time
        time.sleep(1)
        webbrowser.open(f'http://localhost:{PORT}')
    
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    with ReusableTCPServer(("", PORT), KOGameHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n🛑 Server stopped. Goodbye!")
            pass

