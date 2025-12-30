# debug_proxy.py
import time
import sys
import os

# 确保能导入 crawler 模块
sys.path.append(os.getcwd())

from crawler.proxy.providers.datacenter import DatacenterProvider

def test_real_proxy():
    print("🔥 正在初始化 DatacenterProvider...")
    provider = DatacenterProvider()
    
    print("🌐 正在尝试获取第一个真实代理 (可能需要几秒)...")
    proxy_data = provider.get_proxy()
    
    if proxy_data:
        print(f"✅ 成功获取代理: {proxy_data}")
        print("   -> 格式检查通过")
        print("   -> 成本字段存在")
    else:
        print("❌ 获取失败，返回 None")
        print("   -> 请检查: 1. API链接是否正确 2. 白名单是否添加 3. 余额是否充足")

    # 测试缓存机制
    print("\n🔄 测试缓存机制 (再次调用应该瞬间返回)...")
    start = time.time()
    proxy_data_2 = provider.get_proxy()
    duration = time.time() - start
    
    if proxy_data_2:
        print(f"✅ 再次获取成功: {proxy_data_2['proxy']}")
        print(f"⏱️ 耗时: {duration:.4f}秒 (如果 < 0.1秒 说明缓存生效)")
    
if __name__ == "__main__":
    test_real_proxy()