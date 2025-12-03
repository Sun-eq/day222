import requests

# 测试天气API的不同调用方式
def test_weather_api():
    print("🚀 天气API测试 - 版本2")
    print("=" * 30)
    
    # 测试不同的调用方式
    test_cases = [
        # 直接在URL中拼接城市
        "http://api.yujn.cn/api/qqtq.php?city=长沙",
        "http://api.yujn.cn/api/qqtq.php?city=北京",
        "http://api.yujn.cn/api/qqtq.php?city=上海",
        # 尝试使用其他可能的参数名
        "http://api.yujn.cn/api/qqtq.php?location=长沙",
        "http://api.yujn.cn/api/qqtq.php?area=长沙",
    ]
    
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0',
        'api-key': '78014e2ab70959b5'
    }
    
    for i, url in enumerate(test_cases):
        print(f"\n测试用例 {i+1}: {url}")
        print("-" * 30)
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            print(f"状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            print(f"响应编码: {response.encoding}")
            
            # 尝试不同的编码解析
            encodings = ['utf-8', 'gbk', 'gb2312', 'iso-8859-1']
            for encoding in encodings:
                try:
                    content = response.content.decode(encoding)
                    if content.strip():
                        print(f"使用{encoding}解码: {content}")
                        break
                except UnicodeDecodeError:
                    continue
                    
        except Exception as e:
            print(f"请求失败: {e}")

if __name__ == "__main__":
    test_weather_api()