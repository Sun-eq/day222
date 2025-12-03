import requests

# 测试新闻API是否正常工作
url = "https://api.yujn.cn/api/new.php"
headers = {
    'User-Agent': 'xiaoxiaoapi/1.0.0',
    'api-key': '78014e2ab70959b5'
}

try:
    response = requests.get(url, headers=headers)
    response_data = response.json()
    print("新闻API响应状态码:", response.status_code)
    print("新闻API响应数据:", response_data)
    
    if response_data.get('code') == 200:
        print("\n✅ 新闻API测试成功！")
        print(f"获取到 {len(response_data.get('data', []))} 条新闻")
        if response_data.get('data'):
            print("\n第一条新闻信息:")
            first_news = response_data['data'][0]
            print(f"时间: {first_news.get('time')}")
            print(f"标题: {first_news.get('title')}")
            print(f"简介: {first_news.get('brief')}")
            print(f"图片: {first_news.get('image')}")
            print(f"链接: {first_news.get('url')}")
    else:
        print("\n❌ 新闻API测试失败！")
        print(f"错误信息: {response_data.get('msg', '未知错误')}")
except Exception as e:
    print("\n❌ 新闻API请求失败！")
    print(f"错误信息: {e}")