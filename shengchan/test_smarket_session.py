import os.path

import pytest
import re
from playwright.sync_api import sync_playwright
import time
def test_login_save_state():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=500)
        # 远程
        # browser = p.chromium.connect_over_cdp("http://36.134.146.39:9222", timeout=10000)

        context = browser.new_context(viewport={'width': 550, 'height': 700})
        page = context.new_page()
        page.set_default_timeout(20000)

        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index')
        page.wait_for_load_state('networkidle')

        #登录逻辑（现修改为默认验证码位后6位）
        page.wait_for_selector('//input[@placeholder="输入手机号码"]', state='visible')
        page.get_by_role("textbox", name="输入手机号码").fill("15961291352")
        page.get_by_role("textbox", name="输入验证码").fill("291352")
        page.wait_for_timeout(1000)
        page.locator('//*[@class="van-icon van-icon-success"]').click()
        try:
            page.locator('//*[@class="g-button__text" and text()="登录"]').click()
            page.wait_for_selector('//*[text()=" AI豆 "]', state='visible',timeout=10000)
        except Exception as e:
            print('出异常了-----------',e)
        # 等页面加载完成
        page.wait_for_timeout(3000)
        # 保存当前登录状态
        # 登录成功后，将 cookies、localStorage、sessionStorage​ 等数据保存到 state.json；
        # context.storage_state(path=r"D:\Python3122\playwrightchongshi\pythonProject\session\state.json")
        json_path=os.path.join(r'.\session','state.json')
        context.storage_state(path=json_path)
        # 只要 storage_state.json 里有 cookies/sessionStorage，就能保持登录
        browser.close()
        print('代码执行结束-------')

if __name__ == '__main__':
    test_login_save_state()