class KOCheerPad {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.options = {
            onCorrect: null,
            onWrong: null,
            difficulty: 'low',
            mode: 'sidebar', // sidebar, overlay, mini
            allowedTypes: [],
            questionBank: [],
            ...options
        };

        // State
        this.questions = [];
        this.combo = 0;
        this.isFrenzy = false;

        // Event Bus
        this.events = new EventTarget();

        // Bindings
        this.handleAnswer = this.handleAnswer.bind(this);
    }

    init() {
        this.renderBase();
        this.fillQuestions();
    }

    updateConfig(config) {
        const oldMode = this.options.mode;
        this.options = { ...this.options, ...config };

        // Re-render if mode changed
        if (config.mode && config.mode !== oldMode) {
            this.renderBase();
            const list = document.getElementById(this.containerId);
            if (list) list.innerHTML = '';
            this.fillQuestions();
        } else {
            // Just refresh questions
            const list = document.getElementById(this.containerId); // Container ID is actually the list ID in current implementation
            if (list) {
                list.innerHTML = '';
                this.fillQuestions();
            }
        }
    }

    renderBase() {
        const container = document.getElementById(this.containerId);
        if (!container) return;

        // Apply mode classes
        container.classList.remove('ko-pad-sidebar', 'ko-pad-overlay', 'ko-pad-mini');
        container.classList.add('ko-pad-' + this.options.mode);

        // Ensure parent container reflects mode (for positioning)
        const wrapper = container.parentElement;
        if (wrapper && wrapper.classList.contains('ko-cheer-pad')) {
            wrapper.classList.remove('mode-sidebar', 'mode-overlay', 'mode-mini');
            wrapper.classList.add('mode-' + this.options.mode);
        }
    }

    // --- Logic Extracted from KOCore ---

    fillQuestions() {
        const list = document.getElementById('ko-question-list');
        if (!list) return;

        let active = 0;
        for (let c of list.children) {
            if (!c.classList.contains('solved')) active++;
        }

        if (active === 0) {
            list.innerHTML = '';
            active = 0;
        }

        while (active < 3) {
            this.addQuestionUI(list);
            active++;
        }
    }

    addQuestionUI(list) {
        const q = this.generateQuestion();
        const card = document.createElement('div');
        card.className = 'ko-question-card';
        card.id = 'q-' + Date.now() + '-' + Math.floor(Math.random() * 10000);

        card.dataset.answer = q.ans;

        const content = document.createElement('div');
        content.className = 'ko-q-content';
        content.innerHTML = `<div class="ko-q-text">${q.text}</div>`;

        const optionsDiv = document.createElement('div');
        optionsDiv.className = 'ko-q-options';

        q.options.forEach(opt => {
            const btn = document.createElement('button');
            btn.className = 'ko-q-btn';
            btn.textContent = opt;
            btn.addEventListener('click', (e) => {
                // Prevent bubbling if necessary
                e.stopPropagation();
                this.handleAnswer(card, String(opt), String(q.ans));
            });
            optionsDiv.appendChild(btn);
        });

        card.appendChild(content);
        card.appendChild(optionsDiv);

        list.appendChild(card);
        list.scrollTop = list.scrollHeight;
    }

    generateQuestion() {
        const { questionBank, difficulty, allowedTypes } = this.options;

        // 1. Try Question Bank
        if (questionBank && questionBank.length > 0) {
            const candidates = questionBank.filter(q => {
                if (q.status !== 'approved') return false;
                const diffMatch = (q.diff === difficulty);
                if (!allowedTypes || allowedTypes.length === 0) return diffMatch;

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
                return { text: q.q, ans: q.a, options: finalOpts.sort(() => Math.random() - 0.5) };
            }
        }

        // 2. Fallback to Math Generator
        const isMathAllowed = !allowedTypes || allowedTypes.length === 0 || allowedTypes.some(t => t.startsWith('math'));
        if (!isMathAllowed) {
            return {
                text: "⚠️ 暂无题目",
                ans: "OK",
                options: ["OK", "Check", "Settings", "Retry"]
            };
        }

        return this.generateMathQuestion(difficulty);
    }

    generateMathQuestion(difficulty) {
        const op = this.getRandomOp();
        let text, ans, opts;
        const r = (n) => Math.floor(Math.random() * n);

        if (difficulty === 'low') {
            let a = r(100); let b = r(100);
            if (op === '+' || op === 'big_add') {
                ans = a + b; text = `${a} + ${b} = ?`;
            } else {
                if (a < b) [a, b] = [b, a];
                ans = a - b; text = `${a} - ${b} = ?`;
            }
        }
        else if (difficulty === 'mid') {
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
                a = isDecimal ? (Math.random() * 10).toFixed(1) : r(12) + 1;
                b = isDecimal ? (Math.random() * 10).toFixed(1) : r(12) + 1;
                ans = parseFloat(a) * parseFloat(b);
                text = `${a} × ${b} = ?`;
            } else { // div
                b = r(9) + 2; ans = r(12) + 1; a = b * ans;
                text = `${a} ÷ ${b} = ?`;
            }

            if (isDecimal) ans = parseFloat(ans.toFixed(1));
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
                a = isDecimal ? (Math.random() * 10).toFixed(1) : r(10) + 1;
                b = isDecimal ? (Math.random() * 10).toFixed(1) : r(10) + 1;
                ans = parseFloat(a) * parseFloat(b) + parseFloat(c);
                text = `${a} × ${b} + ${c} = ?`;
            } else {
                ans = parseFloat(a) + parseFloat(b) + parseFloat(c);
                text = `${a} + ${b} + ${c} = ?`;
            }

            if (isDecimal) ans = parseFloat(ans.toFixed(1));
        }

        opts = [ans];
        while (opts.length < 4) {
            let diff = (Math.random() * 10 + 1).toFixed(difficulty === 'low' ? 0 : 1);
            let fake = parseFloat(ans) + (Math.random() > 0.5 ? 1 : -1) * parseFloat(diff);
            if (difficulty === 'low') fake = Math.round(fake);
            else fake = parseFloat(fake.toFixed(1));

            if (fake !== ans && !opts.includes(fake)) opts.push(fake);
        }
        return { text: text, ans: ans, options: opts.sort(() => Math.random() - 0.5) };
    }

    getRandomOp() {
        const ops = ['+', '-', 'x', 'div', 'big_add'];
        return ops[Math.floor(Math.random() * ops.length)];
    }

    handleAnswer(card, val, correctVal) {
        if (!card || card.classList.contains('solved')) return;

        if (String(val) === String(correctVal)) {
            // Correct
            card.classList.add('solved');
            card.dataset.wrongCount = '0';

            this.combo++;

            // Toggle Frenzy
            if (this.combo >= 10 && !this.isFrenzy) {
                this.isFrenzy = true;
                this.showFrenzyEffect();
            }

            // Get button position for visual effects
            const cardRect = card.getBoundingClientRect();
            // Try to find the clicked button if possible, otherwise use card center
            // Since we don't have the event object here easily without passing it, use card center
            const center = {
                x: cardRect.left + cardRect.width / 2,
                y: cardRect.top + cardRect.height / 2
            };

            this.emit('correct', {
                cardId: card.id,
                combo: this.combo,
                isFrenzy: this.isFrenzy,
                position: center
            });

            if (this.combo > 1) {
                this.showComboEffect(card, this.combo);
            }

            // Auto-refresh logic (extracted from KOCore but kept within Component)
            // Wait a bit then remove
            setTimeout(() => {
                if (card.parentNode) {
                    // Check if it's the last one
                    const list = card.parentNode;
                    let remainingActive = 0;
                    for (let c of list.children) {
                        if (!c.classList.contains('solved') && c.id !== card.id) remainingActive++;
                    }

                    if (remainingActive === 0) {
                        list.innerHTML = '';
                        this.fillQuestions();
                    } else {
                        card.remove();
                        this.fillQuestions();
                    }
                }
            }, 300);

        } else {
            // Wrong
            this.combo = 0;
            this.isFrenzy = false;
            card.classList.add('wrong');
            const wrongCount = parseInt(card.dataset.wrongCount || '0') + 1;
            card.dataset.wrongCount = wrongCount;

            this.emit('wrong', {
                cardId: card.id,
                wrongCount
            });

            // UI Feedback
            setTimeout(() => {
                card.classList.remove('wrong');
                card.classList.add('retry');

                if (wrongCount >= 3) {
                    card.classList.remove('retry');
                    card.remove();
                    this.fillQuestions();
                }
            }, 600);
        }
    }

    showFrenzyEffect() {
        // Screen shake or flash
        document.body.style.animation = 'ko-shake 0.5s';
        setTimeout(() => document.body.style.animation = '', 500);

        const text = document.createElement('div');
        text.className = 'ko-frenzy-text';
        text.innerText = '🔥 FRENZY MODE! 🔥\nDouble Points!';
        text.style.cssText = `
            position: fixed;
            top: 30%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: #ff5722;
            font-size: 40px;
            font-weight: 900;
            text-align: center;
            text-shadow: 0 0 20px rgba(255, 87, 34, 0.8);
            pointer-events: none;
            z-index: 10002;
            animation: comboFloat 1.5s ease-out forwards;
        `;
        document.body.appendChild(text);
        setTimeout(() => text.remove(), 1500);
    }

    showComboEffect(card, combo) {
        const rect = card.getBoundingClientRect();
        const text = document.createElement('div');
        text.className = 'ko-combo-text';
        text.innerText = `Combo x${combo}!`;
        text.style.cssText = `
            position: fixed;
            top: ${rect.top - 20}px;
            left: ${rect.left + rect.width / 2}px;
            transform: translateX(-50%);
            color: #ffd700;
            font-size: 24px;
            font-weight: bold;
            text-shadow: 0 0 10px rgba(255, 215, 0, 0.8);
            pointer-events: none;
            z-index: 10001;
            animation: comboFloat 0.8s ease-out forwards;
        `;
        document.body.appendChild(text);
        setTimeout(() => text.remove(), 800);
    }

    // Event Bus Helper
    emit(event, detail) {
        this.events.dispatchEvent(new CustomEvent(event, { detail }));
        // Also call callbacks if provided
        if (event === 'correct' && this.options.onCorrect) this.options.onCorrect(detail);
        if (event === 'wrong' && this.options.onWrong) this.options.onWrong(detail);
    }

    on(event, callback) {
        this.events.addEventListener(event, callback);
    }
}

// Attach to window
window.KOCheerPad = KOCheerPad;
