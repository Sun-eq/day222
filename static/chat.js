// 聊天室WebSocket客户端代码

// 全局变量
let socket = null;
const username = '{{ username }}';

// 初始化函数
function initChat() {
    // 引入socket.io客户端库（在HTML中需要先引入）
    // 这里使用Flask-SocketIO自动注入的socket对象
    if (typeof io !== 'undefined') {
        connectSocket();
    } else {
        // 如果socket.io库未加载，使用备用方案
        console.log('Socket.IO库未加载，使用备用WebSocket连接');
        connectWebSocket();
    }
    
    // 绑定DOM事件
    bindEvents();
}

// 使用Socket.IO连接
function connectSocket() {
    // Flask-SocketIO会自动处理连接URL
    socket = io();
    
    // 连接成功
    socket.on('connect', function() {
        console.log('WebSocket连接成功');
        showNotice('已成功连接到服务器');
    });
    
    // 连接断开
    socket.on('disconnect', function() {
        console.log('WebSocket连接断开');
        showNotice('与服务器的连接已断开');
    });
    
    // 接收新消息
    socket.on('new_message', function(data) {
        const isSelf = data.username === username;
        showMessage(data.username, data.message, isSelf, data.timestamp);
        
        // 如果有特殊指令响应
        if (data.response) {
            setTimeout(() => {
                // 如果原始消息包含@成小理，则回复显示为来自"成小理"
                const sender = data.message.includes('@成小理') ? '成小理' : '系统';
                showMessage(sender, data.response, false, data.timestamp);
            }, 300);
        }
    });
    
    // 用户连接通知
    socket.on('user_connected', function(data) {
        updateOnlineUsers(data.online_users);
        if (data.username !== username) {
            showNotice(data.message);
        }
    });
    
    // 用户断开通知
    socket.on('user_disconnected', function(data) {
        updateOnlineUsers(data.online_users);
        showNotice(data.message);
    });
    
    // 接收历史消息
    socket.on('history_messages', function(messages) {
        messages.forEach(msg => {
            const isSelf = msg.username === username;
            showMessage(msg.username, msg.message, isSelf, msg.timestamp);
        });
    });
    
    // 心跳检测
    socket.on('pong', function() {
        console.log('收到心跳响应');
    });
}

// 备用WebSocket连接（直接使用WebSocket API）
function connectWebSocket() {
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}`;
    
    try {
        socket = new WebSocket(wsUrl);
        
        socket.onopen = function() {
            console.log('备用WebSocket连接成功');
            showNotice('已成功连接到服务器');
            
            // 发送登录信息
            socket.send(JSON.stringify({
                type: 'login',
                username: username
            }));
        };
        
        socket.onmessage = function(event) {
            try {
                const data = JSON.parse(event.data);
                
                switch (data.type) {
                    case 'message':
                        const isSelf = data.username === username;
                        showMessage(data.username, data.message, isSelf, data.timestamp);
                        break;
                    case 'user_list':
                        updateOnlineUsers(data.users);
                        break;
                    case 'notice':
                        showNotice(data.message);
                        break;
                }
            } catch (e) {
                console.error('解析消息失败:', e);
            }
        };
        
        socket.onclose = function() {
            console.log('备用WebSocket连接断开');
            showNotice('与服务器的连接已断开');
        };
        
        socket.onerror = function(error) {
            console.error('WebSocket错误:', error);
            showNotice('连接出错，请检查网络');
        };
    } catch (e) {
        console.error('创建WebSocket失败:', e);
        showNotice('无法连接到服务器，请稍后重试');
    }
}

// 绑定DOM事件
function bindEvents() {
    // 发送消息按钮
    $('#btn-send').click(function() {
        sendMessage();
    });
    
    // 回车发送消息
    $('#message-input').keydown(function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // 字符计数
    $('#message-input').on('input', function() {
        const count = $(this).val().length;
        $('#char-count').text(count);
        
        // 自动调整输入框高度
        adjustTextareaHeight(this);
    });
    
    // 退出登录
    $('#btn-logout').click(function() {
        if (socket) {
            if (socket.disconnect) {
                socket.disconnect();
            } else if (socket.close) {
                socket.close();
            }
        }
        window.location.href = '/logout';
    });
    
    // 表情按钮
    $('#btn-emoji').click(function(e) {
        e.stopPropagation();
        $('#emoji-panel').toggle();
    });
    
    // 点击表情插入
    $('.emoji-item').click(function() {
        insertEmoji($(this).text());
    });
    
    // 点击其他区域关闭表情面板
    $(document).click(function(e) {
        if (!$(e.target).closest('#btn-emoji, #emoji-panel').length) {
            $('#emoji-panel').hide();
        }
    });
    
    // 历史记录按钮
    $('#btn-history').click(function() {
        showMessage('系统', '历史记录功能正在建设中...', false);
    });
}

// 发送消息
function sendMessage() {
    const message = $('#message-input').val().trim();
    if (!message) return;
    
    // 如果消息包含@成小理，显示一个"正在等待AI回复"的提示
    if (message.includes('@成小理')) {
        showNotice('正在等待成小理的回复...');
    }
    
    // 清空输入框
    $('#message-input').val('');
    $('#char-count').text('0');
    adjustTextareaHeight($('#message-input')[0]);
    
    // 通过Socket发送消息
    if (socket) {
        if (socket.emit) {
            // Socket.IO方式
            socket.emit('send_message', { message: message });
        } else if (socket.readyState === WebSocket.OPEN) {
            // 原生WebSocket方式
            socket.send(JSON.stringify({
                type: 'message',
                message: message
            }));
        }
    } else {
        // 离线模式：显示自己的消息
        showMessage(username, message, true);
        
        // 模拟特殊指令响应
        checkSpecialCommands(message);
    }
}

// 显示消息
function showMessage(sender, content, isSelf = false, timestamp = null) {
    if (!timestamp) {
        const now = new Date();
        timestamp = now.getHours().toString().padStart(2, '0') + ':' + 
                    now.getMinutes().toString().padStart(2, '0');
    }
    
    const messageClass = isSelf ? 'message self' : 'message';
    
    let messageHtml = '';
    
    // 检查是否是电影类型的响应
    if (typeof content === 'object' && content.type === 'movie') {
        // 生成iframe内容
        messageHtml = `
            <div class="${messageClass}">
                <div class="message-info">
                    <span class="message-user">${sender}</span>
                    <span class="message-time">${timestamp}</span>
                </div>
                <div class="message-content">
                    <div style="margin-bottom: 10px;">为你播放电影：</div>
                    <iframe src="${escapeHtml(content.parse_url)}" 
                            width="400" 
                            height="400" 
                            frameborder="0" 
                            allowfullscreen 
                            sandbox="allow-same-origin allow-scripts allow-popups allow-forms"></iframe>
                    <div style="margin-top: 5px; font-size: 12px; color: #666;">原始链接：${escapeHtml(content.url)}</div>
                </div>
            </div>
        `;
    // 检查是否是音乐类型的响应
    } else if (typeof content === 'object' && content.type === 'music') {
        const musicData = content.data;
        // 生成音乐卡片内容
        messageHtml = `
            <div class="${messageClass}">
                <div class="message-info">
                    <span class="message-user">${sender}</span>
                    <span class="message-time">${timestamp}</span>
                </div>
                <div class="message-content">
                    <div class="music-card">
                        <div class="music-cover">
                            <img src="${escapeHtml(musicData.image)}" alt="音乐封面" onerror="this.src='https://via.placeholder.com/200'">
                        </div>
                        <div class="music-info">
                            <h4 class="music-title">${escapeHtml(musicData.name)}</h4>
                            <p class="music-singer">${escapeHtml(musicData.singer)}</p>
                            <div class="music-player">
                                <audio controls style="width: 100%;">
                                    <source src="${escapeHtml(musicData.url)}" type="audio/mpeg">
                                    您的浏览器不支持音频播放
                                </audio>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    // 检查是否是新闻类型的响应
    } else if (typeof content === 'object' && content.type === 'news') {
        const newsData = content.data;
        // 生成新闻列表内容
        messageHtml = `
            <div class="${messageClass}">
                <div class="message-info">
                    <span class="message-user">${sender}</span>
                    <span class="message-time">${timestamp}</span>
                </div>
                <div class="message-content">
                    <h3 style="margin-bottom: 15px; color: #333;">今日新闻</h3>
                    <div class="news-container">
        `;
        
        // 最多显示5条新闻
        const displayNews = newsData.slice(0, 5);
        displayNews.forEach(news => {
            messageHtml += `
                <div class="news-card">
                    <div class="news-image">
                        <img src="${escapeHtml(news.image)}" alt="新闻图片" onerror="this.src='https://via.placeholder.com/150x100'">
                    </div>
                    <div class="news-content">
                        <div class="news-time">${escapeHtml(news.time)}</div>
                        <h4 class="news-title">
                            <a href="${escapeHtml(news.url)}" target="_blank">${escapeHtml(news.title)}</a>
                        </h4>
                        <p class="news-brief">${escapeHtml(news.brief)}</p>
                    </div>
                </div>
            `;
        });
        
        messageHtml += `
                    </div>
                </div>
            </div>
        `;
    // 检查是否是天气类型的响应
    } else if (typeof content === 'object' && content.type === 'weather') {
        const weatherData = content;
        // 生成天气卡片内容
        messageHtml = `
            <div class="${messageClass}">
                <div class="message-info">
                    <span class="message-user">${sender}</span>
                    <span class="message-time">${timestamp}</span>
                </div>
                <div class="message-content">
                    <div class="weather-card">
                        <div class="weather-header">
                            <h3 class="weather-city">${escapeHtml(weatherData.city)}</h3>
                            <div class="weather-temperature">${escapeHtml(weatherData.temperature)}</div>
                        </div>
                        <div class="weather-condition">${escapeHtml(weatherData.condition)}</div>
                        <div class="weather-indexes">
                            <div class="weather-index">
                                <div class="index-label">感冒指数</div>
                                <div class="index-value">${escapeHtml(weatherData.cold_index)}</div>
                            </div>
                            <div class="weather-index">
                                <div class="index-label">运动指数</div>
                                <div class="index-value">${escapeHtml(weatherData.sport_index)}</div>
                            </div>
                            <div class="weather-index">
                                <div class="index-label">过敏指数</div>
                                <div class="index-value">${escapeHtml(weatherData.allergy_index)}</div>
                            </div>
                            <div class="weather-index">
                                <div class="index-label">穿衣指数</div>
                                <div class="index-value">${escapeHtml(weatherData.clothing_index)}</div>
                            </div>
                            <div class="weather-index">
                                <div class="index-label">洗车指数</div>
                                <div class="index-value">${escapeHtml(weatherData.car_wash_index)}</div>
                            </div>
                            <div class="weather-index">
                                <div class="index-label">紫外线指数</div>
                                <div class="index-value">${escapeHtml(weatherData.uv_index)}</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    } else {
        // 普通文本消息
        messageHtml = `
            <div class="${messageClass}">
                <div class="message-info">
                    <span class="message-user">${sender}</span>
                    <span class="message-time">${timestamp}</span>
                </div>
                <div class="message-content">${escapeHtml(content)}</div>
            </div>
        `;
    }
    
    $('#chat-messages').append(messageHtml);
    
    // 滚动到底部
    scrollToBottom();
}

// 显示系统通知
function showNotice(message) {
    const noticeHtml = `
        <div class="message notice">
            <div class="message-content">${escapeHtml(message)}</div>
        </div>
    `;
    
    $('#chat-messages').append(noticeHtml);
    scrollToBottom();
}

// 更新在线用户列表
function updateOnlineUsers(users) {
    // 更新在线人数
    $('#online-count').text(`${users.length} 人在线`);
    
    // 更新用户列表
    const userList = $('#user-list');
    userList.empty();
    
    users.forEach(user => {
        const isSelf = user === username;
        const userHtml = `
            <div class="user-item ${isSelf ? 'active' : ''}">
                <div class="user-avatar">${escapeHtml(user.charAt(0))}</div>
                <div class="user-name">${escapeHtml(user)}${isSelf ? ' (我)' : ''}</div>
            </div>
        `;
        userList.append(userHtml);
    });
}

// 检查特殊指令（备用方案）
function checkSpecialCommands(message) {
    // 处理@电影命令
    if (message.includes('@电影[')) {
        const match = message.match(/@电影\[(.*?)\]/);
        if (match) {
            const url = match[1];
            const parseServer = 'https://jx.m3u8.tv/jiexi/?url=';
            const parseUrl = parseServer + url;
            
            setTimeout(() => {
                showMessage('系统', {
                    type: 'movie',
                    url: url,
                    parse_url: parseUrl
                }, false);
            }, 500);
            return;
        }
    }
    
    // 处理@音乐一下命令（备用方案）
    if (message.includes('@音乐一下')) {
        const url = "https://v2.xxapi.cn/api/randomkuwo";
        const headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0',
            'api-key': '78014e2ab70959b5'
        };
        
        fetch(url, { headers })  
            .then(response => response.json())
            .then(data => {
                if (data.code === 200) {
                    setTimeout(() => {
                        showMessage('系统', {
                            type: 'music',
                            data: data.data
                        }, false);
                    }, 500);
                } else {
                    setTimeout(() => {
                        showMessage('系统', '获取音乐失败，请稍后重试', false);
                    }, 500);
                }
            })
            .catch(error => {
                console.error('音乐API请求失败:', error);
                setTimeout(() => {
                    showMessage('系统', '获取音乐失败，请稍后重试', false);
                }, 500);
            });
        return;
    }
    
    // 处理@新闻命令（备用方案）
    if (message.includes('@新闻')) {
        const url = "https://api.yujn.cn/api/new.php";
        const headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0',
            'api-key': '78014e2ab70959b5'
        };
        
        fetch(url, { headers })
            .then(response => response.json())
            .then(data => {
                if (data.code === 200) {
                    setTimeout(() => {
                        showMessage('系统', {
                            type: 'news',
                            data: data.data
                        }, false);
                    }, 500);
                } else {
                    setTimeout(() => {
                        showMessage('系统', '获取新闻失败，请稍后重试', false);
                    }, 500);
                }
            })
            .catch(error => {
                console.error('新闻API请求失败:', error);
                setTimeout(() => {
                    showMessage('系统', '获取新闻失败，请稍后重试', false);
                }, 500);
            });
        return;
    }
    
    const commands = {
        '@成小理': '你好！我是成小理，很高兴为你服务！',
        '@天气': '当前天气晴朗，温度25℃（功能开发中）',
        '@小视频': '为你推荐热门小视频（功能开发中）'
    };
    
    for (const [cmd, response] of Object.entries(commands)) {
        if (message.includes(cmd)) {
            setTimeout(() => {
                showMessage('系统', response, false);
            }, 500);
            break;
        }
    }
}

// 插入表情
function insertEmoji(emoji) {
    const input = $('#message-input')[0];
    const start = input.selectionStart;
    const end = input.selectionEnd;
    const value = input.value;
    
    // 插入表情到光标位置
    const newValue = value.substring(0, start) + emoji + value.substring(end);
    input.value = newValue;
    
    // 设置新的光标位置
    const newPos = start + emoji.length;
    input.selectionStart = newPos;
    input.selectionEnd = newPos;
    
    // 聚焦输入框
    input.focus();
    
    // 更新字符计数
    $('#char-count').text(newValue.length);
    
    // 调整输入框高度
    adjustTextareaHeight(input);
    
    // 关闭表情面板
    $('#emoji-panel').hide();
}

// 自动调整文本框高度
function adjustTextareaHeight(textarea) {
    textarea.style.height = 'auto';
    const maxHeight = 120;
    const scrollHeight = textarea.scrollHeight;
    textarea.style.height = Math.min(scrollHeight, maxHeight) + 'px';
}

// 滚动到底部
function scrollToBottom() {
    const chatMessages = $('#chat-messages')[0];
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// HTML转义，防止XSS攻击
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 心跳检测，保持连接
function startHeartbeat() {
    setInterval(() => {
        if (socket) {
            if (socket.emit) {
                socket.emit('ping');
            } else if (socket.readyState === WebSocket.OPEN) {
                socket.send(JSON.stringify({ type: 'ping' }));
            }
        }
    }, 30000); // 每30秒发送一次心跳
}

// 页面加载完成后初始化
$(document).ready(function() {
    // 初始化聊天功能
    initChat();
    
    // 启动心跳检测
    startHeartbeat();
    
    // 初始化在线用户（模拟数据）
    if (!socket || !socket.connected) {
        updateOnlineUsers(['123', '成小理', '音乐一下', '电影爱好者', '天气预报员', '新闻速递', '小视频分享', '复古风']);
    }
});

// 页面关闭时断开连接
window.addEventListener('beforeunload', function() {
    if (socket) {
        if (socket.disconnect) {
            socket.disconnect();
        } else if (socket.close) {
            socket.close();
        }
    }
});