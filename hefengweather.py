# -*- coding: utf-8 -*-
"""
Created on Tue Sep 23 10:33:51 2025

@author: 25807
"""
import time
import requests
import datetime
import os
from dotenv import load_dotenv

load_dotenv()  # 加载.env文件中的环境变量
class QWEATHER:
    _api_host = "n863yw4rgg.re.qweatherapi.com"
    

    def __init__(self, api_key):
        self.API_KEY = api_key

    def search_city(self, location):
        """根据城市名称查询城市ID"""
        url = f"https://{self._api_host}/geo/v2/city/lookup"
        params = {"location": location}
        response = self.http_request_v2(url, method="GET", headers=self.headers(), params=params)
        if response and response.get("code") == "200" and response.get("location"):
            return response["location"][0]["id"]  # 返回第一个匹配的城市ID
        return None

    def get_current_weather(self, location_id):
        """获取指定城市ID的当前天气"""
        url = f"https://{self._api_host}/v7/weather/now"
        params = {"location": location_id}
        response = self.http_request_v2(url, method="GET", headers=self.headers(), params=params)
        return response

    # 生成 headers 头
    def headers(self, params=None):
        headers = {
            'Content-Type': 'application/json',
            'X-QW-Api-Key': f'{self.API_KEY}'
        }
        return headers

    def http_request_v2(self, url, method="GET", headers={}, params=None, max_retries=2, timeout=3):
        headers = headers or {'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.71 Safari/537.36'}
        headers.update(self.headers())
        for attempts in range(1, max_retries + 1):
            try:
                if method == "GET":
                    response = requests.get(url, headers=headers, params=params, timeout=timeout)
                elif method in ("POST", "DELETE"):
                    response = requests.request(method, url, json=params, headers=headers, timeout=timeout)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print([datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), attempts, url, method, params, headers, repr(e)])
                time.sleep(timeout * attempts)
        return None
    
def format_current_weather(response, city_name):
    """格式化输出天气数据"""
    if not response or response.get("code") != "200":
        return f"无法获取{city_name}的天气，请稍后重试"
    else:
        now = response.get("now")
        update_time = response.get("updateTime", "").split("T")[1].split("+")[0]  # 提取时间部分
    
        weather_info = f"{city_name}当前（{update_time}）的天气是{now.get('text', '未知')}，"
        weather_info += f"气温{now.get('temp', '未知')}℃，"
        weather_info += f"{now.get('windDir', '未知')}{now.get('windScale', '未知')}级，"
        weather_info += f"湿度{now.get('humidity', '未知')}%"
        
        return weather_info
    
if __name__ == '__main__':
    api_key = os.getenv('HEFENG_API_KEY')
    client = QWEATHER(api_key)
    
    city_name = input("请输入城市名称（例如：广州）：").strip()
    
    city_id = client.search_city(city_name)
    if not city_id:
        print(f"未找到城市：{city_name}，请检查")
    else:
        weather_response = client.get_current_weather(city_id)
        print(format_current_weather(weather_response, city_name))
        
    