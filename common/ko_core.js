class KOCore {
    // --- Properties ---
    static user = {
        name: "游客",
        id: "guest",
        isGuest: true,
        stats: { totalSolved: 0, correctRate: 0, level: 1 },
        inventoryEnergy: 0,
        createdGames: []
    };
    static gameConfig = null;
    static isGameRunning = false;
    static energy = 0;
    static isManualMode = false;
    static manualTimer = null;
    static difficulty = 'low';
    static questionTimer = null; 
    static questionTimeLeft = 30;
    static progress = {
        level: 1,
        questionsSolved: 0,
        bossActive: false
    };
    static lang = 'zh';
    static questionBank = [];
    static settings = { subject: 'all', type: 'all' };
    static parentSettings = { games: ['all'], types: ['math.calc'] };

    static TYPE_LABELS = {
        'math.calc': '🔢 数学-算术',
        'math.geo': '📐 数学-几何',
        'math.logic': '💡 数学-逻辑',
        'chinese.poem': '📜 语文-古诗',
        'chinese.char': '✍️ 语文-汉字',
        'chinese.idiom': '🗣️ 语文-成语',
        'english.word': '📖 英语-单词',
        'english.grammar': '📝 英语-语法',
        'science.phy': '⚛️ 科学-物理',
        'science.chem': '🧪 科学-化学',
        'science.bio': '🧬 科学-生物',
        'science.astro': '🔭 科学-天文',
        'fun.riddle': '🧩 趣味-猜谜语'
    };

    static TRANS = {
        zh: {
            diff_low: '简单(x1)',
            diff_mid: '中等(x3)',
            diff_high: '困难(x6)',
            timer_warn: '⏳',
            manual_mode: '🎮 手工接管模式',
            boost_title: '必杀技 & 增益',
            energy: '⚡ 能量',
            start_game: '启动游戏',
            pre_game_info: '先答题积攒能量，随时准备战斗！',
            pause_title: '⚡ 能量补充中 ⚡',
            pause_info: '每10题休息时间，抓紧积攒必杀技！',
            resume_btn: '继续战斗',
            boss_title: '⚠️ BOSS 来袭 ⚠️',
            boss_info: '关卡 {level} 守护者出现！',
            fight_btn: '决一死战',
            win_title: '🎉 关卡胜利 🎉',
            win_info: '进入下一关，敌人将更强大！',
            next_level: '下一关',
            restart_level: '🔄 重玩本关',
            exit: '🔙 退出',
            stock: '库存',
            deposit: '存能',
            withdraw: '取能',
            level_display: '第 {level} 关 - 进度: {solved}/30',
            active_subjects: '当前题目: '
        },
        en: {
            diff_low: 'Easy(x1)',
            diff_mid: 'Mid(x3)',
            diff_high: 'Hard(x6)',
            timer_warn: '⏳',
            manual_mode: '🎮 Manual Mode',
            boost_title: 'Ultimates & Boosts',
            energy: '⚡ Energy',
            start_game: 'Start Game',
            pre_game_info: 'Answer quizzes to charge energy!',
            pause_title: '⚡ Recharging ⚡',
            pause_info: 'Rest time! Charge up!',
            resume_btn: 'Resume Fight',
            boss_title: '⚠️ BOSS INCOMING ⚠️',
            boss_info: 'Level {level} Guardian!',
            fight_btn: 'Fight!',
            win_title: '🎉 VICTORY 🎉',
            win_info: 'Next level will be harder!',
            next_level: 'Next Level',
            restart_level: '🔄 Restart',
            exit: '🔙 Exit',
            stock: 'Stock',
            deposit: 'Save',
            withdraw: 'Load',
            level_display: 'Level {level} - Progress: {solved}/30',
            active_subjects: 'Subjects: '
        }
    };

    // --- Core Init ---
    static async init(config) {
        try {
            this.gameConfig = config;
            this.loadUser(); 
            try {
                await this.loadQuestions(); // Now async
            } catch(e) {
                console.error('Failed to load questions, using empty bank:', e);
                this.questionBank = [];
            }
            this.addUniversalBuffs();
            // Try to load saved game progress
            const progressLoaded = this.loadGameProgress();
            this.renderUI();
            this.fillQuestions();
            this.startQuestionTimer();
            
            // If progress was loaded, update UI
            if (progressLoaded) {
                this.updateEnergyUI();
                this.updateProgressUI();
            }
        } catch(e) {
            console.error('KOCore.init error:', e);
            // Fallback: still render UI even if something fails
            if(!document.getElementById('ko-root')) {
                this.renderUI();
            }
        }
    }

    static t(key) {
        return this.TRANS[this.lang][key] || key;
    }

    // --- Account System ---
    static login(username, password) {
        const key = 'ko_user_' + username;
        const data = localStorage.getItem(key);
        if(data) {
            const u = JSON.parse(data);
            if(u.password === password) {
                this.user = u;
                this.user.isGuest = false;
                this.saveUser();
                // Close modal if exists
                const modal = document.getElementById('ko-auth-modal');
                if(modal) modal.style.display = 'none';
                alert('登录成功！欢迎回来 ' + this.user.name);
                // Update UI immediately if on index page
                if(typeof updateUserDisplay === 'function') {
                    updateUserDisplay();
                }
                location.reload();
                return true;
            } else {
                alert('密码错误');
                return false;
            }
        } else {
            alert('用户不存在，请注册');
            return false;
        }
    }

    static register(username, password) {
        const key = 'ko_user_' + username;
        if(localStorage.getItem(key)) {
            alert('用户名已存在');
            return false;
        }
        const newUser = {
            name: username,
            password: password,
            id: 'u_' + Date.now(),
            isGuest: false,
            stats: { totalSolved: 0, correctRate: 0, level: 1 },
            inventoryEnergy: 0,
            createdGames: []
        };
        localStorage.setItem(key, JSON.stringify(newUser));
        this.user = newUser;
        this.saveUser();
        // Close modal if exists
        const modal = document.getElementById('ko-auth-modal');
        if(modal) modal.style.display = 'none';
        alert('注册成功！');
        // Update UI immediately if on index page
        if(typeof updateUserDisplay === 'function') {
            updateUserDisplay();
        }
        location.reload();
        return true;
    }

    static logout() {
        localStorage.removeItem('ko_user');
        location.reload();
    }

    static loadUser() {
        const defaultUser = {
            name: "游客",
            id: 'guest',
            isGuest: true,
            stats: { totalSolved: 0, correctRate: 0, level: 1 },
            inventoryEnergy: 0,
            createdGames: []
        };

        const stored = localStorage.getItem('ko_user');
        if (stored) {
            try {
                const parsed = JSON.parse(stored);
                if(!parsed.isGuest) {
                    const fresh = localStorage.getItem('ko_user_' + parsed.name);
                    if(fresh) this.user = JSON.parse(fresh);
                    else this.user = { ...defaultUser, ...parsed };
                } else {
                     this.user = { ...defaultUser, ...parsed };
                }
            } catch (e) {
                this.user = defaultUser;
            }
        } else {
            this.user = defaultUser;
        }
        
        const pSettings = localStorage.getItem('ko_parent_settings');
        if(pSettings) {
            try { this.parentSettings = JSON.parse(pSettings); } 
            catch(e) { this.parentSettings = { games: [], types: [] }; }
        } else {
            this.parentSettings = { games: ['all'], types: ['math.calc'] };
        }

        const savedSettings = localStorage.getItem('ko_user_settings');
        if (savedSettings) {
            try {
                this.settings = JSON.parse(savedSettings);
                if(!this.settings.type) this.settings.type = 'all';
            } catch(e) { this.settings = { subject: 'all', type: 'all' }; }
        }
        this.lang = this.settings.lang || 'zh';
        const savedDiff = localStorage.getItem('ko_difficulty');
        if (savedDiff) this.difficulty = savedDiff;
        
        this.updateUserUI();
    }

    static saveUser() {
        localStorage.setItem('ko_user', JSON.stringify(this.user));
        if(!this.user.isGuest) {
             localStorage.setItem('ko_user_' + this.user.name, JSON.stringify(this.user));
        }
    }

    // --- 能量库存系统 (所有游戏通用) ---
    // 存入：损失10%手续费
    // 取出：每次只能取库存的10%
    static exchangeEnergy(action) {
        if (action === 'deposit') {
            // 存入：当前能量全部存入，损失10%
            if (this.energy <= 0) {
                this.showBuffEffect('❌ 没有能量可存');
                return;
            }
            const depositAmount = this.energy;
            const actualDeposit = Math.floor(depositAmount * 0.9); // 损失10%
            const fee = depositAmount - actualDeposit;
            
            this.user.inventoryEnergy = (this.user.inventoryEnergy || 0) + actualDeposit;
            this.energy = 0;
            
            this.saveUser();
            this.updateEnergyUI();
            this.updateStockUI();
            this.saveGameProgress();
            
            this.showBuffEffect(`📥 存入 ${actualDeposit}⚡ (手续费 ${fee})`);
            console.log(`Deposited ${depositAmount}, actual: ${actualDeposit}, fee: ${fee}, stock: ${this.user.inventoryEnergy}`);
            
        } else if (action === 'withdraw') {
            // 取出：只能取库存的10%
            const stock = this.user.inventoryEnergy || 0;
            if (stock <= 0) {
                this.showBuffEffect('❌ 库存为空');
                return;
            }
            const withdrawAmount = Math.max(1, Math.floor(stock * 0.1)); // 至少取出1点
            
            this.user.inventoryEnergy = stock - withdrawAmount;
            this.energy += withdrawAmount;
            
            this.saveUser();
            this.updateEnergyUI();
            this.updateStockUI();
            this.saveGameProgress();
            
            this.showBuffEffect(`📤 取出 ${withdrawAmount}⚡`);
            console.log(`Withdrew ${withdrawAmount}, remaining stock: ${this.user.inventoryEnergy}`);
        }
    }
    
    static updateStockUI() {
        const stockEl = document.getElementById('ko-stock-val');
        if (stockEl) {
            stockEl.textContent = this.user.inventoryEnergy || 0;
        }
    }

    // --- 全局进度保存/加载 (KO Games统一管理) ---
    static GLOBAL_PROGRESS_KEY = 'ko_global_progress';
    
    static saveGameProgress() {
        // 保存全局进度（所有游戏共享）
        const progressData = {
            energy: this.energy,
            progress: { ...this.progress },
            difficulty: this.difficulty,
            totalQuestionsAnswered: this.progress.questionsSolved,
            currentLevel: this.progress.level,
            timestamp: Date.now()
        };
        localStorage.setItem(this.GLOBAL_PROGRESS_KEY, JSON.stringify(progressData));
        console.log('Progress saved:', progressData);
    }

    static loadGameProgress() {
        const saved = localStorage.getItem(this.GLOBAL_PROGRESS_KEY);
        if (saved) {
            try {
                const progressData = JSON.parse(saved);
                // 24小时内有效
                const age = Date.now() - (progressData.timestamp || 0);
                if (age < 24 * 60 * 60 * 1000) {
                    this.energy = progressData.energy || 0;
                    if (progressData.progress) {
                        this.progress = { ...this.progress, ...progressData.progress };
                    }
                    if (progressData.difficulty) {
                        this.difficulty = progressData.difficulty;
                    }
                    console.log('Progress loaded:', progressData);
                    return true;
                } else {
                    // 过期，清除旧数据
                    this.clearGameProgress();
                }
            } catch(e) {
                console.error('Failed to load game progress:', e);
            }
        }
        return false;
    }

    static clearGameProgress() {
        localStorage.removeItem(this.GLOBAL_PROGRESS_KEY);
        this.progress = { level: 1, questionsSolved: 0, bossActive: false };
        this.energy = 0;
    }
    
    // 获取全局进度（供首页使用）
    static getGlobalProgress() {
        const saved = localStorage.getItem(this.GLOBAL_PROGRESS_KEY);
        if (saved) {
            try {
                const progressData = JSON.parse(saved);
                const age = Date.now() - (progressData.timestamp || 0);
                if (age < 24 * 60 * 60 * 1000) {
                    return {
                        level: progressData.progress?.level || 1,
                        questionsSolved: progressData.progress?.questionsSolved || 0,
                        energy: progressData.energy || 0,
                        difficulty: progressData.difficulty || 'low',
                        isValid: true
                    };
                }
            } catch(e) {}
        }
        return { level: 1, questionsSolved: 0, energy: 0, difficulty: 'low', isValid: false };
    }

    static updateUserUI() {
        // Update top bar logic if needed
    }

    static getActiveTypeLabels() {
        const types = this.parentSettings.types || [];
        if (types.length === 0) return '默认 (Default)';
        return types.map(t => this.TYPE_LABELS[t] || t).join(', ');
    }

    static updateOverlayContent(el, mode) {
        if (!el) return;
        el.style.display = 'flex';
        const typeInfo = `<div style="font-size:14px;color:#aaa;margin-top:10px;border-top:1px solid #333;padding-top:5px;">
            ${this.t('active_subjects')} <span style="color:#00e676">${this.getActiveTypeLabels()}</span>
        </div>`;

        if (mode === 'start') {
            el.innerHTML = `
                <div class="ko-overlay-title">${document.title}</div>
                <button class="ko-start-btn" onclick="KOCore.startGame()">${this.t('start_game')}</button>
                <div class="ko-start-info">${this.t('pre_game_info')}</div>
                ${typeInfo}
            `;
        } else if (mode === 'pause') {
            el.innerHTML = `
                <div class="ko-overlay-title">${this.t('pause_title')}</div>
                <div class="ko-start-info">${this.t('pause_info')}</div>
                <button class="ko-start-btn" onclick="KOCore.resumeGame()">${this.t('resume_btn')}</button>
                ${typeInfo}
            `;
        } else if (mode === 'boss') {
            el.innerHTML = `
                <div class="ko-overlay-title" style="color:#ff5252">${this.t('boss_title')}</div>
                <div class="ko-start-info">${this.t('boss_info').replace('{level}', this.progress.level)}</div>
                <button class="ko-start-btn" onclick="KOCore.resumeGame()">${this.t('fight_btn')}</button>
            `;
        } else if (mode === 'victory') {
            el.innerHTML = `
                <div class="ko-overlay-title" style="color:#ffd700">${this.t('win_title')}</div>
                <div class="ko-start-info">${this.t('win_info')}</div>
                <button class="ko-start-btn" onclick="KOCore.nextLevel()">${this.t('next_level')}</button>
            `;
        }
    }

    static showAuthModal() {
        let modal = document.getElementById('ko-auth-modal');
        if(!modal) {
            modal = document.createElement('div');
            modal.id = 'ko-auth-modal';
            modal.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.8);z-index:10000;display:flex;justify-content:center;align-items:center;';
            modal.innerHTML = `
                <div style="background:#1a1a2e;padding:30px;border-radius:15px;border:2px solid #0f3460;width:300px;text-align:center;">
                    <h2 style="color:#e94560;margin-bottom:20px;">登录 / 注册</h2>
                    <input type="text" id="ko-auth-user" placeholder="用户名" style="width:100%;padding:10px;margin-bottom:10px;background:#0f3460;border:none;color:white;border-radius:5px;">
                    <input type="password" id="ko-auth-pass" placeholder="密码" style="width:100%;padding:10px;margin-bottom:20px;background:#0f3460;border:none;color:white;border-radius:5px;">
                    <div style="display:flex;gap:10px;">
                        <button onclick="KOCore.handleAuth('login')" style="flex:1;padding:10px;background:#00e676;border:none;border-radius:5px;cursor:pointer;font-weight:bold;">登录</button>
                        <button onclick="KOCore.handleAuth('register')" style="flex:1;padding:10px;background:#2196f3;border:none;border-radius:5px;cursor:pointer;font-weight:bold;color:white;">注册</button>
                    </div>
                    <button onclick="document.getElementById('ko-auth-modal').style.display='none'" style="margin-top:15px;background:none;border:none;color:#aaa;cursor:pointer;">关闭</button>
                </div>
            `;
            document.body.appendChild(modal);
        }
        modal.style.display = 'flex';
    }

    static handleAuth(type) {
        const u = document.getElementById('ko-auth-user').value;
        const p = document.getElementById('ko-auth-pass').value;
        if(!u || !p) return alert('请输入用户名和密码');
        if(type === 'login') this.login(u, p);
        else this.register(u, p);
    }

    static async loadQuestions() {
        try {
            // Load user's hidden question IDs from localStorage
            const hiddenIds = JSON.parse(localStorage.getItem('ko_hidden_questions') || '[]');
            
            // Add timestamp to prevent browser caching
            const timestamp = new Date().getTime();
            const res = await fetch(`http://localhost:8070/api/questions?_t=${timestamp}`, {
                cache: 'no-store',
                headers: {
                    'Cache-Control': 'no-cache'
                }
            });
            const data = await res.json();
            let questions = data.questions || [];
            
            // Filter out hidden questions for this user
            questions = questions.filter(q => !hiddenIds.includes(String(q.id)));
            
            this.questionBank = questions;
            console.log(`Loaded ${questions.length} questions from server`);
        } catch(e) {
            console.error('Failed to load questions from server:', e);
            this.questionBank = [];
        }
    }

    static addUniversalBuffs() {
        if (!this.gameConfig.boosts) this.gameConfig.boosts = [];
        if (this.gameConfig.boosts.find(b => b.id === 'univ_manual')) return;

        // 手工接管图标 - 游戏手柄
        const iconManual = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a2 2 0 0 1 2 2v2h4a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-4v4h2a2 2 0 0 1 2 2v2H6v-2a2 2 0 0 1 2-2h2v-4H6a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h4V4a2 2 0 0 1 2-2z" stroke="none" fill="#ff5722"/><path d="M12 6v12M6 12h12" stroke="#fff"/></svg>`;
        
        // 生命恢复图标 - 爱心
        const iconHeal = `<svg viewBox="0 0 24 24" fill="#e91e63"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>`;
        
        // 攻击增强图标 - 剑
        const iconAtk = `<svg viewBox="0 0 24 24" fill="#ff9800"><path d="M6.92 5L5 7l4 4-2 2 1.5 1.5L11 12l2 2-2.5 2.5L12 18l4-4 2 2 2-1.92-9-9zm11.49 7.5L17 14l2 2 1.5-1.5-2.09-2z"/><path d="M19 3l2 2-4 4-2-2z"/></svg>`;
        
        // 防御增强图标 - 盾牌
        const iconDef = `<svg viewBox="0 0 24 24" fill="#2196f3"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm0 10.99h7c-.53 4.12-3.28 7.79-7 8.94V12H5V6.3l7-3.11v8.8z"/></svg>`;
        
        this.gameConfig.boosts.push(
            { id: 'univ_manual', name: this.lang === 'zh' ? '手工接管' : 'Manual', cost: 20, desc: this.lang === 'zh' ? '控制60秒' : '60s control', icon: iconManual },
            { id: 'univ_heal', name: this.lang === 'zh' ? '生命恢复' : 'Heal', cost: 8, desc: this.lang === 'zh' ? '恢复生命' : 'Restore HP', icon: iconHeal },
            { id: 'univ_atk', name: this.lang === 'zh' ? '攻击增强' : 'ATK Up', cost: 10, desc: this.lang === 'zh' ? '伤害+50%' : 'DMG+50%', icon: iconAtk },
            { id: 'univ_def', name: this.lang === 'zh' ? '防御增强' : 'DEF Up', cost: 10, desc: this.lang === 'zh' ? '减伤30%' : 'DEF+30%', icon: iconDef }
        );
    }

    // --- UI Rendering ---
    static renderUI() {
        if(!document.getElementById('ko-core-css')) {
            const link = document.createElement('link');
            link.id = 'ko-core-css';
            link.rel = 'stylesheet';
            link.href = '../common/ko_core.css';
            document.head.appendChild(link);
        }

        let root = document.getElementById('ko-root');
        if (root) root.remove();
        root = document.createElement('div');
        root.id = 'ko-root';
        root.style.cssText = 'position:absolute;top:0;left:0;width:100%;height:100%;z-index:9999;background:var(--ko-bg);';

        const topBar = document.createElement('div');
        topBar.id = 'ko-top-bar';
        
        topBar.innerHTML = `
            <div class="ko-user-info">
                <div class="ko-avatar">🎓</div>
                <div>
                    <div class="ko-username">${this.user.name}</div>
                    <div style="font-size:12px; color:#aaa;">Lv.${this.user.stats.level}</div>
                </div>
                <div class="ko-level-display" id="ko-level-display"></div>
                
                <div style="margin-left:20px; display:flex; align-items:center; gap:8px; background:rgba(0,0,0,0.4); padding:8px 15px; border-radius:25px; border:1px solid #4a4a8a;">
                    <span style="color:#ffd700; font-size:14px; font-weight:bold;">🏦 <span id="ko-stock-val">${this.user.inventoryEnergy || 0}</span></span>
                    <button id="btn-withdraw" onclick="KOCore.exchangeEnergy('withdraw')" title="取出库存10%" style="background:linear-gradient(135deg,#00e676,#00c853);border:none;border-radius:15px;padding:4px 10px;cursor:pointer;color:#000;font-weight:bold;font-size:11px;">取出</button>
                    <button id="btn-deposit" onclick="KOCore.exchangeEnergy('deposit')" title="存入(手续费10%)" style="background:linear-gradient(135deg,#ff5252,#d32f2f);border:none;border-radius:15px;padding:4px 10px;cursor:pointer;color:#fff;font-weight:bold;font-size:11px;">存入</button>
                </div>
            </div>
            <div style="display:flex; gap:10px">
                <button class="ko-back-btn" onclick="KOCore.restartLevel()">${this.t('restart_level')}</button>
                <a href="../index.html" class="ko-back-btn">${this.t('exit')}</a>
            </div>
        `;

        const container = document.createElement('div');
        container.id = 'ko-game-container';
        const canvasArea = document.createElement('div');
        canvasArea.id = 'ko-game-canvas-area';
        
        const manualInd = document.createElement('div');
        manualInd.id = 'ko-manual-indicator';
        manualInd.innerHTML = `${this.t('manual_mode')} <span id="ko-manual-time">60</span>s`;
        root.appendChild(manualInd);

        const panel = document.createElement('div');
        panel.id = 'ko-control-panel';
        
        // Categorize boosts: ultimates (game-specific), game boosts (game-specific), universal boosts
        const ultimates = [];
        const gameBoosts = [];
        const universalBoosts = [];
        
        this.gameConfig.boosts.forEach(b => {
            if (b.id && b.id.startsWith('univ_')) {
                universalBoosts.push(b);
            } else if (b.type === 'ultimate') {
                ultimates.push(b);
            } else {
                gameBoosts.push(b);
            }
        });
        
        const renderBoostGroup = (boosts, title) => {
            if (boosts.length === 0) return '';
            let html = `<div class="ko-boost-group">
                <div class="ko-boost-group-title">${title}</div>
                <div class="ko-boost-group-list">`;
            boosts.forEach(b => {
                const icon = b.icon || `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/></svg>`;
                html += `
                    <button class="ko-boost-btn" id="btn-${b.id}" onclick="KOCore.useBoost('${b.id}')" disabled>
                        <div class="ko-boost-icon">${icon}</div>
                        <div class="ko-boost-info">
                            <span style="font-size:14px">${b.name}</span>
                            <span class="ko-boost-cost">⚡ ${b.cost}</span>
                        </div>
                    </button>
                `;
            });
            html += `</div></div>`;
            return html;
        };

        const boostHtml = `
            ${renderBoostGroup(ultimates, this.lang === 'zh' ? '必杀技' : 'Ultimates')}
            ${renderBoostGroup(gameBoosts, this.lang === 'zh' ? '专属增益' : 'Game Boosts')}
            ${renderBoostGroup(universalBoosts, this.lang === 'zh' ? '通用增益' : 'Universal Boosts')}
        `;

        panel.innerHTML = `
            <div class="ko-cheer-pad" id="ko-cheer-pad">
                <div class="ko-pad-header">
                    <div style="display:flex;align-items:center;gap:10px;">
                        <span>KO Cheer Pad</span>
                        <div class="ko-diff-select">
                            <button class="ko-diff-btn ${this.difficulty==='low'?'active':''}" onclick="KOCore.setDiff('low', this)">${this.t('diff_low')}</button>
                            <button class="ko-diff-btn ${this.difficulty==='mid'?'active':''}" onclick="KOCore.setDiff('mid', this)">${this.t('diff_mid')}</button>
                            <button class="ko-diff-btn ${this.difficulty==='high'?'active':''}" onclick="KOCore.setDiff('high', this)">${this.t('diff_high')}</button>
                        </div>
                        <div id="ko-q-timer-display" style="margin-left:10px; font-family:monospace; color:#aaa;">${this.t('timer_warn')} 30s</div>
                    </div>
                    <span id="ko-energy-display" style="color:var(--ko-warning)">${this.t('energy')}: 0</span>
                </div>
                <div class="ko-question-list" id="ko-question-list"></div>
            </div>
            <div class="ko-boost-section">
                ${boostHtml}
            </div>
        `;

        container.appendChild(canvasArea);
        container.appendChild(panel);

        const overlay = document.createElement('div');
        overlay.id = 'ko-game-overlay';
        this.updateOverlayContent(overlay, 'start');

        root.append(topBar, container, overlay);
        document.body.appendChild(root);
        
        this.updateProgressUI();

        // Ensure container is rendered and has dimensions before calling onInit
        setTimeout(() => {
            // Force layout calculation
            const rect = canvasArea.getBoundingClientRect();
            if(rect.width === 0 || rect.height === 0) {
                // If still no size, wait a bit more
                setTimeout(() => {
                    if(this.gameConfig.onInit) this.gameConfig.onInit(canvasArea);
                }, 100);
            } else {
                if(this.gameConfig.onInit) this.gameConfig.onInit(canvasArea);
            }
        }, 100);
    }

    // --- Quiz Logic ---
    static fillQuestions() {
        const list = document.getElementById('ko-question-list');
        if(!list) return;
        
        let active = 0;
        for(let c of list.children) {
            if(!c.classList.contains('solved')) active++;
        }
        
        // If all questions are solved (active === 0), clear and fill with 3 new questions
        if(active === 0) {
            list.innerHTML = '';
            active = 0;
        }
        
        while(active < 3) { 
            this.addQuestionUI();
            active++;
        }
    }

    static addQuestionUI() {
        const q = this.generateQuestion();
        const card = document.createElement('div');
        card.className = 'ko-question-card';
        card.id = 'q-' + Date.now() + '-' + Math.floor(Math.random() * 10000);
        
        // 存储正确答案到data属性（避免特殊字符问题）
        card.dataset.answer = q.ans;

        // 创建题目内容
        const content = document.createElement('div');
        content.className = 'ko-q-content';
        content.innerHTML = `<div class="ko-q-text">${q.text}</div>`;
        
        // 创建选项区域
        const optionsDiv = document.createElement('div');
        optionsDiv.className = 'ko-q-options';
        
        // 使用事件监听器而不是内联onclick（避免特殊字符转义问题）
        q.options.forEach(opt => {
            const btn = document.createElement('button');
            btn.className = 'ko-q-btn';
            btn.textContent = opt;
            btn.addEventListener('click', () => {
                KOCore.answer(card.id, String(opt), String(q.ans));
            });
            optionsDiv.appendChild(btn);
        });
        
        card.appendChild(content);
        card.appendChild(optionsDiv);
        
        const list = document.getElementById('ko-question-list');
        if (list) {
            list.appendChild(card);
            list.scrollTop = list.scrollHeight;
        }
    }

    static generateQuestion() {
        if (this.questionBank.length > 0) {
            const candidates = this.questionBank.filter(q => {
                // Only use approved questions
                if (q.status !== 'approved') return false;
                
                const diffMatch = (q.diff === this.difficulty);
                const allowedTypes = this.parentSettings.types || [];
                if (allowedTypes.length === 0) return false;

                let typeMatch = false;
                for (const allowed of allowedTypes) {
                    if (q.sub === allowed || q.sub.startsWith(allowed + '.')) {
                        typeMatch = true;
                        break;
                    }
                }
                return diffMatch && typeMatch;
            });

            if (candidates.length > 0) {
                const q = candidates[Math.floor(Math.random() * candidates.length)];
                let finalOpts = q.opts.concat([q.a]);
                finalOpts = [...new Set(finalOpts)];
                return { text: q.q, ans: q.a, options: finalOpts.sort(()=>Math.random()-0.5) };
            }
        }

        const allowedTypes = this.parentSettings.types || [];
        const isMathAllowed = allowedTypes.length === 0 || allowedTypes.some(t => t.startsWith('math'));
        
        if (!isMathAllowed) {
            return {
                text: "⚠️ 题库中没有找到指定难度的题目",
                ans: "OK",
                options: ["OK", "Check Settings", "Import Data", "Retry"]
            };
        }

        const op = this.getRandomOp();
        let text, ans, opts;

        if (this.difficulty === 'low') {
            let a = r(100); let b = r(100);
            if (op === '+' || op === 'big_add') {
                ans = a + b; text = `${a} + ${b} = ?`;
            } else {
                if (a < b) [a, b] = [b, a];
                ans = a - b; text = `${a} - ${b} = ?`;
            }
        } 
        else if (this.difficulty === 'mid') {
            let isDecimal = Math.random() > 0.5;
            let a = r(100); let b = r(100);
            
            if (isDecimal) {
                a = (Math.random() * 100).toFixed(1);
                b = (Math.random() * 100).toFixed(1);
            }

            if (op === '+' || op === 'big_add') {
                ans = parseFloat(a) + parseFloat(b);
                text = `${a} + ${b} = ?`;
            } else if (op === '-') {
                if (parseFloat(a) < parseFloat(b)) [a, b] = [b, a];
                ans = parseFloat(a) - parseFloat(b);
                text = `${a} - ${b} = ?`;
            } else if (op === 'x') {
                a = isDecimal ? (Math.random()*10).toFixed(1) : r(12)+1;
                b = isDecimal ? (Math.random()*10).toFixed(1) : r(12)+1;
                ans = parseFloat(a) * parseFloat(b);
                text = `${a} × ${b} = ?`;
            } else { // div
                b = r(9)+2; ans = r(12)+1; a = b * ans;
                text = `${a} ÷ ${b} = ?`;
            }
            
            if(isDecimal) ans = parseFloat(ans.toFixed(1));
        } 
        else {
            let isDecimal = Math.random() > 0.5;
            let a = r(100); let b = r(50); let c = r(20);
            if (isDecimal) {
                a = (Math.random() * 50).toFixed(1);
                b = (Math.random() * 20).toFixed(1);
                c = (Math.random() * 10).toFixed(1);
            }
            
            let pattern = Math.random();
            if (pattern < 0.33) {
                ans = parseFloat(a) + parseFloat(b) - parseFloat(c);
                text = `${a} + ${b} - ${c} = ?`;
            } else if (pattern < 0.66) {
                a = isDecimal ? (Math.random()*10).toFixed(1) : r(10)+1; 
                b = isDecimal ? (Math.random()*10).toFixed(1) : r(10)+1;
                ans = parseFloat(a) * parseFloat(b) + parseFloat(c);
                text = `${a} × ${b} + ${c} = ?`;
            } else {
                ans = parseFloat(a) + parseFloat(b) + parseFloat(c);
                text = `${a} + ${b} + ${c} = ?`;
            }
            
            if(isDecimal) ans = parseFloat(ans.toFixed(1));
        }

        opts = [ans];
        while(opts.length < 4) {
            let diff = (Math.random() * 10 + 1).toFixed(this.difficulty === 'low' ? 0 : 1);
            let fake = parseFloat(ans) + (Math.random() > 0.5 ? 1 : -1) * parseFloat(diff);
            if (this.difficulty === 'low') fake = Math.round(fake);
            else fake = parseFloat(fake.toFixed(1));
            
            if(fake !== ans && !opts.includes(fake)) opts.push(fake);
        }
        return { text: text, ans: ans, options: opts.sort(()=>Math.random()-0.5) };
    }

    static getRandomOp() {
        const ops = ['+', '-', 'x', 'div', 'big_add'];
        return ops[Math.floor(Math.random() * ops.length)];
    }

    static answer(cardId, val, correctVal) {
        const card = document.getElementById(cardId);
        if(!card || card.classList.contains('solved')) return;

        if(String(val) === String(correctVal)) {
            // ✅ 答对：获得能量
            card.classList.add('solved');
            card.dataset.wrongCount = '0'; // 清除错误计数
            
            let mult = 1;
            if (this.difficulty === 'mid') mult = 3;
            if (this.difficulty === 'high') mult = 6;
            
            this.energy += mult;
            this.progress.questionsSolved++;
            this.updateEnergyUI();
            this.updateProgressUI();
            this.resetQuestionTimer();
            this.saveGameProgress(); // Save progress after answering
            
            // Check if this is the last active question
            const list = document.getElementById('ko-question-list');
            let remainingActive = 0;
            if(list) {
                for(let c of list.children) {
                    if(!c.classList.contains('solved') && c.id !== cardId) {
                        remainingActive++;
                    }
                }
            }
            
            // If this was the last question, immediately refresh all questions
            if(remainingActive === 0) {
                setTimeout(() => {
                    if(list) list.innerHTML = '';
                    this.fillQuestions();
                }, 300);
            } else {
                setTimeout(() => { card.remove(); this.fillQuestions(); }, 300);
            }
            
            this.checkEvents();

            if(this.isGameRunning && this.gameConfig.onAnswerCorrect) {
                this.gameConfig.onAnswerCorrect();
            }
        } else {
            // ❌ 答错：扣除一半分数（四舍五入），标记错误，重新作答
            card.classList.add('wrong');
            
            // 计算扣分：简单扣1，中等扣2，困难扣3
            let penalty = 1;
            if (this.difficulty === 'mid') penalty = Math.round(3 / 2); // 2
            if (this.difficulty === 'high') penalty = Math.round(6 / 2); // 3
            
            // 扣除能量（不能为负）
            this.energy = Math.max(0, this.energy - penalty);
            this.updateEnergyUI();
            this.saveGameProgress();
            
            // 记录错误次数
            const wrongCount = parseInt(card.dataset.wrongCount || '0') + 1;
            card.dataset.wrongCount = wrongCount;
            
            // 显示扣分提示
            const penaltyTip = document.createElement('div');
            penaltyTip.className = 'ko-penalty-tip';
            penaltyTip.innerText = `-${penalty} ⚡`;
            penaltyTip.style.cssText = `
                position: absolute; top: 50%; left: 50%;
                transform: translate(-50%, -50%);
                color: #ff5252; font-size: 24px; font-weight: bold;
                text-shadow: 0 0 10px rgba(255,82,82,0.8);
                animation: penaltyFade 0.8s ease-out forwards;
                pointer-events: none; z-index: 100;
            `;
            card.style.position = 'relative';
            card.appendChild(penaltyTip);
            
            // 标记为错误状态，提示用户重新作答
            setTimeout(() => {
                card.classList.remove('wrong');
                card.classList.add('retry');
                penaltyTip.remove();
                
                // 如果连续答错3次，替换为新题目
                if (wrongCount >= 3) {
                    card.classList.remove('retry');
                    card.remove();
                    this.fillQuestions();
                }
            }, 600);
            
            // 触发答错回调（如果游戏定义了）
            if(this.isGameRunning && this.gameConfig.onAnswerWrong) {
                this.gameConfig.onAnswerWrong();
            }
        }
    }

    static checkEvents() {
        const q = this.progress.questionsSolved;
        if (q % 10 === 0 && q !== 30 && this.isGameRunning) {
            this.pauseGameForCharge();
            this.saveGameProgress(); // Save progress at checkpoint
        }
        if (q >= 30 && !this.progress.bossActive) {
            this.triggerBoss();
            this.saveGameProgress(); // Save progress before boss
        }
    }

    static updateProgressUI() {
        const disp = document.getElementById('ko-level-display');
        if(disp) disp.innerText = this.t('level_display').replace('{level}', this.progress.level).replace('{solved}', this.progress.questionsSolved);
    }

    static updateEnergyUI() {
        const el = document.getElementById('ko-energy-display');
        if (el) el.innerText = `${this.t('energy')}: ${this.energy}`;
        this.gameConfig.boosts.forEach(b => {
            const btn = document.getElementById(`btn-${b.id}`);
            if (btn) btn.disabled = this.energy < b.cost;
        });
    }

    static useBoost(boostId) {
        const b = this.gameConfig.boosts.find(x => x.id === boostId);
        if(!b) return;
        if(this.energy >= b.cost) {
            this.energy -= b.cost;
            this.updateEnergyUI();
            this.saveGameProgress(); // Save progress after using boost
            
            if (boostId === 'univ_manual') {
                // 手工接管：60秒完全控制角色
                this.activateManualMode();
            } else if (boostId === 'univ_heal') {
                // 生命恢复：恢复生命值（如果游戏支持）
                if (this.gameConfig.onBuffHeal) {
                    this.gameConfig.onBuffHeal(3); // 恢复3点生命
                    this.showBuffEffect('💚 +HP');
                } else {
                    this.showBuffEffect('❌ 无效');
                    this.energy += b.cost; // 退还能量
                    this.updateEnergyUI();
                }
            } else if (boostId === 'univ_atk') {
                // 攻击增强：伤害+50%（如果游戏支持）
                if (this.gameConfig.onBuffAtk) {
                    this.gameConfig.onBuffAtk(1.5, 10); // 1.5倍伤害，持续10秒
                    this.showBuffEffect('⚔️ ATK+50%');
                } else {
                    this.showBuffEffect('❌ 无效');
                    this.energy += b.cost; // 退还能量
                    this.updateEnergyUI();
                }
            } else if (boostId === 'univ_def') {
                // 防御增强：减伤30%（如果游戏支持）
                if (this.gameConfig.onBuffDef) {
                    this.gameConfig.onBuffDef(0.7, 10); // 受到伤害70%，持续10秒
                    this.showBuffEffect('🛡️ DEF+30%');
                } else {
                    this.showBuffEffect('❌ 无效');
                    this.energy += b.cost; // 退还能量
                    this.updateEnergyUI();
                }
            } else {
                // 游戏专属技能
                if(this.gameConfig.onBoostTrigger) this.gameConfig.onBoostTrigger(boostId);
            }
        }
    }
    
    // 显示增益效果提示
    static showBuffEffect(text) {
        let indicator = document.getElementById('ko-buff-indicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.id = 'ko-buff-indicator';
            indicator.style.cssText = `
                position: fixed;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                background: rgba(0,0,0,0.8);
                color: #fff;
                padding: 15px 30px;
                border-radius: 10px;
                font-size: 24px;
                font-weight: bold;
                z-index: 10000;
                pointer-events: none;
                opacity: 0;
                transition: opacity 0.3s;
            `;
            document.body.appendChild(indicator);
        }
        indicator.textContent = text;
        indicator.style.opacity = '1';
        setTimeout(() => {
            indicator.style.opacity = '0';
        }, 1500);
    }

    // --- Game Flow ---
    static startGame() {
        this.isGameRunning = true;
        document.getElementById('ko-game-overlay').style.display = 'none';
        this.resetQuestionTimer();
        this.saveGameProgress(); // Save progress when starting game
        if(this.gameConfig.onStart) this.gameConfig.onStart();
    }

    static pauseGameForCharge() {
        this.isGameRunning = false;
        this.updateOverlayContent(document.getElementById('ko-game-overlay'), 'pause');
        this.saveGameProgress(); // Save progress when pausing
        if(this.gameConfig.onPause) this.gameConfig.onPause();
    }

    static resumeGame() {
        this.isGameRunning = true;
        document.getElementById('ko-game-overlay').style.display = 'none';
        this.saveGameProgress(); // Save progress when resuming
        if(this.gameConfig.onResume) this.gameConfig.onResume();
    }

    static triggerBoss() {
        this.progress.bossActive = true;
        this.isGameRunning = false;
        this.saveGameProgress(); // Save progress before boss fight
        this.updateOverlayContent(document.getElementById('ko-game-overlay'), 'boss');
        if(this.gameConfig.onBossWarning) this.gameConfig.onBossWarning();
    }

    static levelComplete() {
        this.isGameRunning = false;
        this.updateOverlayContent(document.getElementById('ko-game-overlay'), 'victory');
    }

    static async nextLevel() {
        this.progress.level++;
        this.progress.questionsSolved = 0;
        this.progress.bossActive = false;
        this.updateProgressUI();
        this.saveGameProgress(); // Save progress when level up
        // Reload questions at start of new level to get latest from server
        await this.loadQuestions();
        this.resumeGame();
        if(this.gameConfig.onLevelStart) this.gameConfig.onLevelStart(this.progress.level);
    }

    static restartLevel() {
        this.deactivateManualMode();
        this.progress.questionsSolved = 0;
        this.progress.bossActive = false;
        this.energy = 0;
        this.updateProgressUI();
        this.updateEnergyUI();
        this.clearGameProgress(); // Clear saved progress when restarting
        document.getElementById('ko-question-list').innerHTML = '';
        // Reload questions to get latest from server
        this.loadQuestions().then(() => {
            this.fillQuestions();
        });
        if(this.gameConfig.onInit) {
            document.getElementById('ko-game-canvas-area').innerHTML = '';
            this.gameConfig.onInit(document.getElementById('ko-game-canvas-area'));
        }
        this.updateOverlayContent(document.getElementById('ko-game-overlay'), 'start');
    }
    
    // Add method to refresh questions manually
    static async refreshQuestions() {
        await this.loadQuestions();
        document.getElementById('ko-question-list').innerHTML = '';
        this.fillQuestions();
        console.log('Questions refreshed');
    }

    // --- Difficulty ---
    static setDiff(mode, btn) {
        this.difficulty = mode;
        localStorage.setItem('ko_difficulty', mode);
        
        const btns = document.querySelectorAll('.ko-diff-btn');
        btns.forEach(b => b.classList.remove('active'));
        if(btn) btn.classList.add('active');
        
        const list = document.getElementById('ko-question-list');
        if(list) {
            list.innerHTML = '';
            this.fillQuestions();
        }
    }

    // --- Manual Override ---
    static activateManualMode() {
        this.isManualMode = true;
        const el = document.getElementById('ko-manual-indicator');
        el.style.display = 'block';
        let timeLeft = 60;
        
        if (this.manualTimer) clearInterval(this.manualTimer);
        this.manualTimer = setInterval(() => {
            timeLeft--;
            document.getElementById('ko-manual-time').innerText = timeLeft;
            if (timeLeft <= 0) {
                this.deactivateManualMode();
            }
        }, 1000);

        if (this.gameConfig.onManualStart) this.gameConfig.onManualStart();
    }

    static deactivateManualMode() {
        this.isManualMode = false;
        if (this.manualTimer) clearInterval(this.manualTimer);
        document.getElementById('ko-manual-indicator').style.display = 'none';
        if (this.gameConfig.onManualEnd) this.gameConfig.onManualEnd();
    }

    // --- Question Timer ---
    static startQuestionTimer() {
        // Clear existing timer if any
        if (this.questionTimer) {
            clearInterval(this.questionTimer);
        }
        
        this.questionTimeLeft = 30;
        this.updateQuestionTimerDisplay();
        
        this.questionTimer = setInterval(() => {
            if (this.isGameRunning) {
                this.questionTimeLeft--;
                this.updateQuestionTimerDisplay();
                
                if (this.questionTimeLeft <= 0) {
                    // Time's up - reset timer
                    this.questionTimeLeft = 30;
                }
            }
        }, 1000);
    }

    static resetQuestionTimer() {
        this.questionTimeLeft = 30;
        this.updateQuestionTimerDisplay();
    }

    static updateQuestionTimerDisplay() {
        const timerEl = document.getElementById('ko-q-timer-display');
        if (timerEl) {
            const warn = this.questionTimeLeft <= 10 ? this.t('timer_warn') + ' ' : '';
            timerEl.textContent = `${warn}${this.questionTimeLeft}s`;
            timerEl.style.color = this.questionTimeLeft <= 10 ? '#ff5252' : '#aaa';
        }
    }
}

function r(n) { return Math.floor(Math.random() * n); }
