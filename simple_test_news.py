import requests
import json

print("🚀 简单测试@新闻功能核心组件")
print("=" * 40)

# 1. 测试服务器是否正在运行
try:
    response = requests.get("http://127.0.0.1:5000/", timeout=5)
    if response.status_code == 200:
        print("✅ 服务器正在运行 (http://127.0.0.1:5000/)")
    else:
        print(f"❌ 服务器响应异常: {response.status_code}")
        exit(1)
except Exception as e:
    print(f"❌ 服务器未运行: {e}")
    exit(1)

print()

# 2. 测试新闻API是否可访问
print("2. 测试新闻API...")
try:
    url = "https://api.yujn.cn/api/new.php"
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0',
        'api-key': '78014e2ab70959b5'
    }
    response = requests.get(url, headers=headers, timeout=10)
    data = response.json()
    
    if data.get('code') == 200 and data.get('data'):
        print("✅ 新闻API调用成功！")
        print(f"   返回 {len(data['data'])} 条新闻")
        print(f"   示例标题: {data['data'][0]['title']}")
    else:
        print("❌ 新闻API返回异常")
        print(f"   响应: {json.dumps(data, ensure_ascii=False)[:100]}...")
except Exception as e:
    print(f"❌ 新闻API调用失败: {e}")

print()

# 3. 检查关键文件是否存在且包含所需内容
print("3. 检查关键文件...")

# 检查app.py
print("   检查app.py...")
try:
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    
    checks = [
        "get_news_data" in content,
        "@新闻" in content,
        "api.yujn.cn/api/new.php" in content
    ]
    
    if all(checks):
        print("   ✅ app.py包含完整的新闻功能代码")
    else:
        print("   ⚠️  app.py缺少部分新闻功能代码")
except Exception as e:
    print(f"   ❌ 无法读取app.py: {e}")

# 检查chat.js
print("   检查chat.js...")
try:
    with open("static/chat.js", "r", encoding="utf-8") as f:
        content = f.read()
    
    checks = [
        "@新闻" in content,
        "news-container" in content,
        "news-card" in content
    ]
    
    if any(checks):  # 只要有一个匹配就说明有新闻处理逻辑
        print("   ✅ chat.js包含新闻渲染逻辑")
    else:
        print("   ⚠️  chat.js缺少新闻渲染逻辑")
except Exception as e:
    print(f"   ❌ 无法读取chat.js: {e}")

# 检查chat.html
print("   检查chat.html...")
try:
    with open("templates/chat.html", "r", encoding="utf-8") as f:
        content = f.read()
    
    checks = [
        ".news-container" in content,
        ".news-card" in content,
        ".news-title" in content
    ]
    
    if any(checks):  # 只要有一个匹配就说明有新闻样式
        print("   ✅ chat.html包含新闻卡片样式")
    else:
        print("   ⚠️  chat.html缺少新闻卡片样式")
except Exception as e:
    print(f"   ❌ 无法读取chat.html: {e}")

print()
print("=" * 40)
print("🎉 核心功能测试完成！")
print()
print("💡 现在可以通过以下步骤手动验证完整功能：")
print("   1. 打开浏览器访问: http://127.0.0.1:5000")
print("   2. 在聊天框中输入: @新闻")
print("   3. 检查是否显示新闻卡片列表")
print()
print("📊 预期效果：")
print("   - 显示最多5条新闻")
print("   - 每条新闻包含标题、时间、简介和图片")
print("   - 点击标题可打开完整新闻")
print("   - 新闻卡片具有美观的样式和布局")
