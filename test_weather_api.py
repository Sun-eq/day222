import requests
import json

# 测试天气API
def test_weather_api(city="长沙"):
    print("🚀 天气API测试")
    print(f"城市: {city}")
    print("=" * 30)
    
    url = "http://api.yujn.cn/api/qqtq.php"
    params = {
        "city": city
    }
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0',
        'api-key': '78014e2ab70959b5'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        print(f"请求URL: {response.url}")
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        # 尝试解析JSON
        try:
            data = response.json()
            print("\n✅ 响应是有效的JSON格式")
            print(f"JSON数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
            return True
        except json.JSONDecodeError:
            print("\n⚠️  响应不是JSON格式，可能是纯文本")
            return True
            
    except Exception as e:
        print(f"\n❌ API请求失败: {e}")
        return False

if __name__ == "__main__":
    # 测试不同城市
    cities = ["长沙", "北京", "上海", "广州", "深圳"]
    for city in cities:
        test_weather_api(city)
        print("\n" + "="*50 + "\n")