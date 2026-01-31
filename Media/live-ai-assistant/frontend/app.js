/**
 * 直播AI问答助手 - 前端应用
 */

class LiveAssistant {
    constructor() {
        this.ws = null;
        this.currentQuestionId = null;
        this.isConnected = false;

        // DOM元素
        this.elements = {
            statusDot: document.getElementById('statusDot'),
            statusText: document.getElementById('statusText'),
            pendingCount: document.getElementById('pendingCount'),
            answeredCount: document.getElementById('answeredCount'),
            transcript: document.getElementById('transcript'),
            currentQuestion: document.getElementById('currentQuestion'),
            aiAnswer: document.getElementById('aiAnswer'),
            queueList: document.getElementById('queueList')
        };

        this.init();
    }

    init() {
        this.connect();
        this.bindKeyboard();
    }

    connect() {
        const wsUrl = `ws://${window.location.host}/ws`;
        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
            this.isConnected = true;
            this.updateStatus('listening', '监听中');
        };

        this.ws.onclose = () => {
            this.isConnected = false;
            this.updateStatus('disconnected', '已断开');
            // 自动重连
            setTimeout(() => this.connect(), 3000);
        };

        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };

        this.ws.onmessage = (event) => {
            const msg = JSON.parse(event.data);
            this.handleMessage(msg);
        };
    }

    handleMessage(msg) {
        switch (msg.type) {
            case 'transcript':
                this.updateTranscript(msg.data.text, msg.data.is_final);
                break;
            case 'question':
                this.showQuestion(msg.data.id, msg.data.text);
                break;
            case 'answer_chunk':
                this.appendAnswer(msg.data.chunk);
                break;
            case 'answer_complete':
                this.completeAnswer(msg.data.answer);
                break;
            case 'status':
                this.handleStatusUpdate(msg.data);
                break;
            case 'queue':
                this.updateQueue(msg.data);
                break;
        }
    }

    updateStatus(status, text) {
        const dot = this.elements.statusDot;
        dot.className = 'status-dot ' + status;
        this.elements.statusText.textContent = text;
    }

    handleStatusUpdate(data) {
        const statusMap = {
            'listening': '监听中',
            'paused': '已暂停',
            'generating': '生成中...',
            'idle': '空闲'
        };
        this.updateStatus(data.status, statusMap[data.status] || data.status);
    }

    updateTranscript(text, isFinal) {
        const el = this.elements.transcript;
        if (isFinal) {
            el.innerHTML += text + ' ';
            // 保持滚动到底部
            el.scrollTop = el.scrollHeight;
        } else {
            // 中间结果，显示在末尾
            const existing = el.innerHTML.replace(/<span class="interim">.*<\/span>/, '');
            el.innerHTML = existing + `<span class="interim" style="color: #888">${text}</span>`;
        }
    }

    showQuestion(id, text) {
        this.currentQuestionId = id;
        this.elements.currentQuestion.innerHTML = `"${text}"`;
        this.elements.currentQuestion.classList.add('highlight');

        // 清空之前的回答
        this.elements.aiAnswer.innerHTML = '<span class="placeholder">按 Enter 确认后生成回答...</span>';

        // 移除高亮动画
        setTimeout(() => {
            this.elements.currentQuestion.classList.remove('highlight');
        }, 500);
    }

    appendAnswer(chunk) {
        const el = this.elements.aiAnswer;
        if (el.querySelector('.placeholder')) {
            el.innerHTML = '';
        }
        el.innerHTML += chunk;
    }

    completeAnswer(answer) {
        // 回答已完成，可以添加完成标记
    }

    updateQueue(data) {
        this.elements.pendingCount.textContent = data.pending;
        this.elements.answeredCount.textContent = data.answered;

        const list = this.elements.queueList;
        if (data.preview && data.preview.length > 0) {
            list.innerHTML = data.preview
                .map(q => `<li>${q}</li>`)
                .join('');
        } else {
            list.innerHTML = '<li class="placeholder">暂无待回答问题</li>';
        }
    }

    // 发送消息到服务器
    send(type, data = {}) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type, data }));
        }
    }

    // 键盘控制
    bindKeyboard() {
        document.addEventListener('keydown', (e) => {
            switch (e.key) {
                case 'Escape':
                case 'F1':
                    e.preventDefault();
                    this.send('skip');
                    break;
                case 'Enter':
                case 'F2':
                    e.preventDefault();
                    this.send('confirm');
                    break;
                case ' ':
                case 'F3':
                    e.preventDefault();
                    this.send('next');
                    break;
                case 'p':
                case 'P':
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        this.send('pause');
                    }
                    break;
            }
        });
    }
}

// 启动应用
document.addEventListener('DOMContentLoaded', () => {
    window.app = new LiveAssistant();
});
