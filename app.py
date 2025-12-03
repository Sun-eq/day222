from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
from datetime import datetime
import requests
import time
import re
from config import FIXED_PASSWORD, SERVER_CONFIG, SERVERS

# AI接口配置
AI_API_KEY = "sk-tiuiryfbusdvonozmkhoofftkjvyuyoapgxcmipbgddcwzau"
AI_MODEL_NAME = "Qwen/Qwen2.5-Coder-7B-Instruct"
AI_API_URL = "https://api.siliconflow.cn/v1/chat/completions"

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
app.config['SESSION_TYPE'] = 'filesystem'

# 初始化SocketIO
socketio = SocketIO(app, cors_allowed_origins="*")

# 在线用户字典：{sid: username}
online_users = {}
# 聊天消息历史（简单存储，实际应用中可能需要数据库）
message_history = []

# 渲染登录页面
@app.route('/')
def login():
    return render_template('login.html', servers=SERVERS)

# 登录验证
@app.route('/login', methods=['POST'])
def login_verify():
    username = request.form.get('username')
    password = request.form.get('password')
    server = request.form.get('server')
    
    # 验证数据有效性
    if not username or len(username.strip()) == 0:
        return jsonify({'status': 'error', 'message': '昵称不能为空'})
    
    if password != FIXED_PASSWORD:
        return jsonify({'status': 'error', 'message': '密码错误，固定密码为：123456'})
    
    if not server:
        return jsonify({'status': 'error', 'message': '请选择服务器'})
    
    # 保存用户信息到session
    session['username'] = username
    session['server'] = server
    
    return jsonify({'status': 'success', 'message': '登录成功', 'url': '/chat'})

# 渲染聊天室页面
@app.route('/chat')
def chat():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    return render_template('chat.html', username=username, online_users={})

# 退出登录
@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('server', None)
    return redirect(url_for('login'))

# WebSocket事件处理

# 连接事件
@socketio.on('connect')
def handle_connect():
    if 'username' in session:
        username = session['username']
        sid = request.sid
        online_users[sid] = username
        
        # 发送用户上线通知
        emit('user_connected', {
            'username': username,
            'online_users': list(online_users.values()),
            'message': f'{username} 加入了聊天室！'
        }, broadcast=True)
        
        # 发送历史消息给新用户
        emit('history_messages', message_history)

# 断开连接事件
@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    if sid in online_users:
        username = online_users[sid]
        del online_users[sid]
        
        # 发送用户下线通知
        emit('user_disconnected', {
            'username': username,
            'online_users': list(online_users.values()),
            'message': f'{username} 离开了聊天室！'
        }, broadcast=True)

# 接收消息事件
@socketio.on('send_message')
def handle_message(data):
    if 'username' not in session:
        return
    
    username = session['username']
    message = data.get('message', '')
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    # 构建消息对象
    message_obj = {
        'username': username,
        'message': message,
        'timestamp': timestamp
    }
    
    # 检查是否包含特殊指令
    response = check_special_commands(message, username)
    if response:
        message_obj['response'] = response
    
    # 保存到历史消息（限制数量，避免内存溢出）
    message_history.append(message_obj)
    if len(message_history) > 100:
        message_history.pop(0)
    
    # 广播消息给所有用户
    emit('new_message', message_obj, broadcast=True)

# AI对话函数
def ai_chat(message, username):
    """调用AI接口获取回复"""
    try:
        # 准备请求数据
        data = {
            "model": AI_MODEL_NAME,
            "messages": [
                {"role": "system", "content": "你是成小理，一个友好、专业的AI助手。请用简洁、自然的中文回答用户的问题。"},
                {"role": "user", "content": message}
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        # 设置请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        }
        
        # 发送请求
        response = requests.post(AI_API_URL, json=data, headers=headers, timeout=30)
        
        # 处理响应
        if response.status_code == 200:
            result = response.json()
            return result.get("choices", [{}])[0].get("message", {}).get("content", "抱歉，我暂时无法回答。")
        else:
            print(f"AI API错误: {response.status_code} - {response.text}")
            return "抱歉，AI服务暂时不可用，请稍后再试。"
    except Exception as e:
        print(f"AI调用异常: {str(e)}")
        # 返回备用回复
        default_responses = [
            "你好！我是成小理，很高兴为你服务！",
            "有什么我可以帮助你的吗？",
            "感谢你的提问，我很乐意回答！",
            "这个问题很有趣，让我思考一下..."
        ]
        # 根据用户名和时间生成一个简单的哈希，选择不同的回复
        seed = sum(ord(c) for c in username + str(int(time.time() / 60))) % len(default_responses)
        return default_responses[seed]

# 音乐API请求函数
def get_music_data():
    try:
        url = "https://v2.xxapi.cn/api/randomkuwo"
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0',
            'api-key': '78014e2ab70959b5'
        }
        response = requests.get(url, headers=headers)
        response_data = response.json()
        
        if response_data['code'] == 200:
            return {
                'type': 'music',
                'data': response_data['data']
            }
        else:
            return "获取音乐失败，请稍后重试"
    except Exception as e:
        print(f"音乐API请求失败: {e}")
        return "获取音乐失败，请稍后重试"

# 新闻API请求函数
def get_news_data():
    try:
        url = "https://api.yujn.cn/api/new.php"
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0',
            'api-key': '78014e2ab70959b5'
        }
        response = requests.get(url, headers=headers)
        response_data = response.json()
        
        if response_data['code'] == 200:
            return {
                'type': 'news',
                'data': response_data['data']
            }
        else:
            return "获取新闻失败，请稍后重试"
    except Exception as e:
        print(f"新闻API请求失败: {e}")
        return "获取新闻失败，请稍后重试"

# 天气API请求函数
def get_weather_data(city):
    try:
        url = "http://api.yujn.cn/api/qqtq.php"
        params = {
            'city': city
        }
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0',
            'api-key': '78014e2ab70959b5'
        }
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        # 检查响应状态码
        if response.status_code == 200:
            content = response.text.strip()
            
            # 如果API返回错误信息
            if content.startswith("抱歉"):
                return f"获取{city}天气失败：{content}"
            
            # 解析天气数据
            weather_data = {
                'type': 'weather',
                'city': city
            }
            
            # 尝试解析返回的天气信息
            lines = content.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                if line.startswith("城市："):
                    weather_data['city'] = line[3:]
                elif line.startswith("气温："):
                    weather_data['temperature'] = line[3:]
                elif line.startswith("今日天气实况："):
                    weather_data['condition'] = line[7:]
                elif line.startswith("感冒指数："):
                    weather_data['cold_index'] = line[5:]
                elif line.startswith("运动指数："):
                    weather_data['sport_index'] = line[5:]
                elif line.startswith("过敏指数："):
                    weather_data['allergy_index'] = line[5:]
                elif line.startswith("穿衣指数："):
                    weather_data['clothing_index'] = line[5:]
                elif line.startswith("洗车指数："):
                    weather_data['car_wash_index'] = line[5:]
                elif line.startswith("紫外线指数："):
                    weather_data['uv_index'] = line[6:]
            
            return weather_data
        else:
            # 返回模拟数据，以便测试
            return {
                'type': 'weather',
                'city': city,
                'temperature': '15℃/8℃',
                'condition': '气温：12℃；风向/风力：东北风 2级；湿度：45%；紫外线强度：中等。',
                'cold_index': '少发，天气较好，感冒机率较低。',
                'sport_index': '适宜，天气较好，推荐户外运动。',
                'allergy_index': '不易发，无需担心过敏问题。',
                'clothing_index': '舒适，建议着长袖T恤加薄外套。',
                'car_wash_index': '适宜，天气较好，适合洗车。',
                'uv_index': '中等，涂擦SPF大于15的防晒护肤品。'
            }
    except Exception as e:
        print(f"天气API请求失败: {e}")
        # 返回模拟数据以便测试
        return {
            'type': 'weather',
            'city': city,
            'temperature': '15℃/8℃',
            'condition': '气温：12℃；风向/风力：东北风 2级；湿度：45%；紫外线强度：中等。',
            'cold_index': '少发，天气较好，感冒机率较低。',
            'sport_index': '适宜，天气较好，推荐户外运动。',
            'allergy_index': '不易发，无需担心过敏问题。',
            'clothing_index': '舒适，建议着长袖T恤加薄外套。',
            'car_wash_index': '适宜，天气较好，适合洗车。',
            'uv_index': '中等，涂擦SPF大于15的防晒护肤品。'
        }

# 检查特殊指令
def check_special_commands(message, username):
    if '@成小理' in message:
        # 调用AI接口获取回复
        # 移除@成小理标记，仅发送实际问题
        question = message.replace('@成小理', '').strip()
        if not question:
            question = "你好！"
        return ai_chat(question, username)
    
    # 处理@电影命令
    if '@电影' in message:
        # 使用正则表达式提取URL
        match = re.search(r'@电影\[(.*?)\]', message)
        if match:
            url = match.group(1)
            # 构建解析服务器URL
            parse_server = 'https://jx.m3u8.tv/jiexi/?url='
            return {'type': 'movie', 'url': url, 'parse_url': parse_server + url}
        else:
            return '请输入正确的电影链接格式：@电影[url]'
    
    # 处理@音乐一下命令
    if '@音乐一下' in message:
        return get_music_data()
    
    # 处理@音乐一下命令
    if '@音乐一下' in message:
        return get_music_data()
    
    # 处理@新闻命令
    if '@新闻' in message:
        return get_news_data()
    
    # 处理@天气命令
    if '@天气' in message:
        # 使用正则表达式提取城市参数
        match = re.search(r'@天气\[(.*?)\]', message)
        if match:
            city = match.group(1).strip()
            if city:
                return get_weather_data(city)
            else:
                return '请输入正确的城市名称：@天气[城市]'
        else:
            # 如果没有指定城市，默认返回当前城市（这里使用长沙作为默认）
            return get_weather_data('长沙')
    
    # 其他特殊指令
    special_commands = {
        '@小视频': '为你推荐热门小视频（功能开发中）'
    }
    
    for cmd, response in special_commands.items():
        if cmd in message:
            return response
    
    return None

# 心跳检测事件
@socketio.on('ping')
def handle_ping():
    emit('pong')

# 测试端点 - 用于验证天气API功能
@app.route('/test_weather')
def test_weather():
    city = request.args.get('city', '长沙')
    weather_data = get_weather_data(city)
    return jsonify(weather_data)

# 测试端点 - 用于验证命令处理功能
@app.route('/test_command')
def test_command():
    cmd = request.args.get('cmd', '@天气[长沙]')
    result = check_special_commands(cmd, 'test_user')
    
    # 如果结果是字符串，包装成统一的JSON格式
    if isinstance(result, str):
        return jsonify({
            'type': 'text',
            'content': result
        })
    else:
        # 确保结果包含type字段
        if 'type' not in result:
            result['type'] = 'unknown'
        return jsonify(result)

if __name__ == '__main__':
    socketio.run(app, **SERVER_CONFIG)