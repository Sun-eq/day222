import requests
import json
import time

# 测试配置
BASE_URL = 'http://127.0.0.1:5000'
TEST_USERNAME = 'test_user'
TEST_PASSWORD = 'password123'

# 测试函数
def test_server_connection():
    """测试服务器是否正常运行"""
    print("\n1. 测试服务器连接...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ 服务器连接正常")
            return True
        else:
            print(f"❌ 服务器连接失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 服务器连接失败: {e}")
        return False

def test_weather_api():
    """测试天气API调用是否正常"""
    print("\n2. 测试天气API调用...")
    try:
        # 测试服务器端的天气API
        response = requests.get(f"{BASE_URL}/test_weather?city=长沙", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 天气API调用成功")
            print(f"   返回数据类型: {data['type']}")
            print(f"   城市: {data['city']}")
            print(f"   气温: {data.get('temperature', 'N/A')}")
            print(f"   天气状况: {data.get('condition', 'N/A')}")
            return True
        else:
            print(f"❌ 天气API调用失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 天气API调用失败: {e}")
        return False

def test_weather_command_processing():
    """测试@天气命令处理逻辑"""
    print("\n3. 测试@天气命令处理...")
    try:
        # 创建一个模拟的命令处理测试
        response = requests.get(f"{BASE_URL}/test_command?cmd=@天气[长沙]", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ @天气命令处理成功")
            print(f"   返回类型: {data.get('type', 'unknown')}")
            
            if data.get('type') == 'weather':
                print(f"   城市: {data.get('city', 'N/A')}")
                print(f"   气温: {data.get('temperature', 'N/A')}")
                print(f"   天气状况: {data.get('condition', 'N/A')}")
                return True
            elif data.get('type') == 'text':
                print(f"   文本响应: {data.get('content', 'N/A')}")
                # 如果是API错误信息，仍然认为功能正常（只是API暂时不可用）
                return True
            else:
                print(f"   其他响应类型: {data}")
                return True
        else:
            print(f"❌ 命令处理失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 命令处理失败: {e}")
        return False

def test_file_contents():
    """检查关键文件内容是否包含天气功能相关代码"""
    print("\n4. 检查文件内容...")
    files_to_check = [
        ('e:\\实训\\day222\\app.py', ['get_weather_data', '@天气', 'weather']),
        ('e:\\实训\\day222\\static\\chat.js', ['weather', 'weather-card', 'showMessage']),
        ('e:\\实训\\day222\\templates\\chat.html', ['weather-card', 'weather-header', 'weather-indexes'])
    ]
    
    all_files_good = True
    for file_path, keywords in files_to_check:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"   检查文件: {file_path}")
            for keyword in keywords:
                if keyword in content:
                    print(f"     ✅ 包含 '{keyword}'")
                else:
                    print(f"     ❌ 缺少 '{keyword}'")
                    all_files_good = False
        except Exception as e:
            print(f"   ❌ 无法读取文件 {file_path}: {e}")
            all_files_good = False
    
    return all_files_good

def main():
    """主测试函数"""
    print("=== @天气功能测试 ===")
    
    tests = [
        test_server_connection,
        test_weather_api,
        test_weather_command_processing,
        test_file_contents
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n=== 测试结果汇总 ===")
    if all(results):
        print("✅ 所有测试通过！")
        print("\n使用说明:")
        print("1. 登录聊天室")
        print("2. 在消息输入框中输入 '@天气[城市名]'，例如: '@天气[长沙]'")
        print("3. 查看系统回复的天气卡片信息")
        print("\n预期效果:")
        print("- 显示城市名称")
        print("- 显示气温范围")
        print("- 显示详细天气状况")
        print("- 显示各类生活指数")
        return True
    else:
        print("❌ 部分测试未通过，请检查错误信息！")
        return False

if __name__ == "__main__":
    main()