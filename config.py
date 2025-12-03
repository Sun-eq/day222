# 聊天室配置文件

# 服务器列表配置
SERVERS = [
    {"id": "server1", "name": "选择服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server2", "name": "1号服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server3", "name": "2号服务器", "url": "ws://127.0.0.1:5000"},
    {"id": "server4", "name": "公网服务器", "url": "http://4i6j52r3t6hd.ngrok.xiaomiqiu123.top"}
]

# 固定密码
FIXED_PASSWORD = "123456"

# 服务器配置
SERVER_CONFIG = {
    "host": "127.0.0.1",
    "port": 5000,
    "debug": True
}

# 支持的特殊指令列表
SUPPORTED_COMMANDS = [
    "@成小理",
    "@音乐一下",
    "@电影",
    "@天气",
    "@新闻",
    "@小视频"
]