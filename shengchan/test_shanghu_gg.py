import pytest
from playwright.sync_api import sync_playwright
from datetime import datetime, time

from postting import hanshu,email

def get_time_range_status():
    """获取当前时间是否在指定范围内"""
    # 获取当前时间
    current_time = datetime.now()
    current_date = current_time.date()
    # current_date = datetime(2026,3,14).date() #调试用----------------------------
    current_hour = current_time.hour
    current_minute = current_time.minute

    # 定义每天的开始和结束时间
    start_time = time(9, 15)  # 09:15
    print(f'开始时间：{start_time}')
    end_time = time(23, 0)  # 23:00

    # 定义日期范围
    start_date = datetime(2026, 3, 9).date()  # 2026/03/09
    end_date = datetime(2026, 3, 15).date()  # 2026/03/15

    # 判断是否在日期范围内
    in_date_range = start_date <= current_date <= end_date

    # 判断是否在当天的时间范围内
    current_time_only = time(current_hour, current_minute)
    # current_time_only = time(23, 30) #调试用-------------------------------
    in_time_range = start_time <= current_time_only <= end_time

    # 同时满足日期和时间条件
    in_range = in_date_range and in_time_range

    print(f'当前时间：{current_time.strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'日期范围：{start_date} 到 {end_date}')
    print(f'时间范围：{start_time} 到 {end_time}')
    print(f'是否在指定范围内：{in_range}')

    return in_range, current_time,current_date,end_date


@pytest.fixture(scope='class')
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 800, 'height': 800})
        page = context.new_page()
        page.set_default_timeout(6000)
        yield page
        context.close()
        browser.close()

receiver_emails = ['15961291352@139.com']
class Testgongg:
    def test_rwxshanghu(self,page):
            in_range, current_time,current_date,end_date = get_time_range_status()

            page.goto('http://183.207.215.251:38760/testmerchant-view/login')
            # page.goto('https://wap.js.10086.cn/hyl/content/common/maintenanceHigh.html')
            print('进入任我选商户管理系统')
            page.wait_for_load_state('load')

            try:
                if in_range:
                    # 在指定日期和时间范围内执行 应看任我选商户页面
                    page.get_by_text('登录').first.wait_for(state='visible')
                    page.wait_for_selector('.el-input-group__append', state='visible')
                    page.wait_for_selector('//*[@type="text"]', state='visible')
                    print('【OK】开放期间，测试入口打开，显示任我选商户系统页面,')
                    page.wait_for_timeout(1000)
                else:
                    # 代码 2：不在指定日期和时间范围内执行  应看到公告
                    locator = page.locator('//*[@class="maintenance" and contains(text(),"尊敬的用户")]')
                    locator.wait_for(state='visible')
                    gonggao_text = locator.text_content()
                    print(f'【ok】非开放期间，测试入口关闭，显示维护公告：\n{gonggao_text}')
            except Exception as e:
                # 开放时间内用显示任我选页面，所以判断的是维护公告页面
                error = str(e)
                if in_range:
                    locator = page.locator('//*[@class="maintenance" and contains(text(),"尊敬的用户")]')
                    if locator.is_visible():
                        locatortext = locator.text_content()
                        print('元素为：', locatortext)
                        gonggao_text = '【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警'
                        email.send_email_gonggao('任我选商户管理系统', receiver_emails, error, gonggao_text)
                        print('【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警')
                elif not in_range:
                    # 非开放时间，应看到维护公告，所以判断的是登录页面
                    page.get_by_text('登录').first.wait_for(state='visible')
                    page.wait_for_selector('.el-input-group__append', state='visible')
                    locator_type = page.locator('//*[@type="text"]').first.get_attribute('type')
                    print('get_attribute为：', locator_type)
                    gonggao_text = '【error】非开放期间，测试环境入口可以访问，显示任我选商户页面，触发邮件告警'
                    email.send_email_gonggao('任我选商户管理系统', receiver_emails, error, gonggao_text)
                    print('【error】非开放期间，测试环境入口可以访问，显示任我选商户页面，触发邮件告警')
                elif current_date > end_date:
                    page.get_by_text('登录').first.wait_for(state='visible')
                    page.wait_for_selector('.el-input-group__append', state='visible')
                    print('【ok】一直开放期间，测试入口打开，显示任我选商户页面')
    # @pytest.mark.skip
    def test_zbhsh_shanghu(self, page):
        in_range, current_time, current_date, end_date = get_time_range_status()

        page.goto('https://wap.js.10086.cn/dicp/malladminUAT/malladmin/login')
        # page.goto('https://wap.js.10086.cn/hyl/content/common/maintenanceHigh.html')
        print('进入周边好生活商户平台')
        page.wait_for_load_state('load')
        try:
            if in_range:
                # 在指定日期和时间范围内执行 应看到登录元素等
                page.locator('.login__input').first.wait_for(state='visible')
                page.locator('//*[@class="login__action" and contains(text(),"登录")]').wait_for(state='visible')
                print('【OK】开放期间，测试入口打开，显示周边好生活页面,')
                page.wait_for_timeout(1000)
            else:
                # 代码 2：不在指定日期和时间范围内执行  应看到公告
                locator = page.locator('//*[@class="maintenance" and contains(text(),"尊敬的用户")]')
                locator.wait_for(state='visible')
                gonggao_text = locator.text_content()
                print(f'【ok】非开放期间，测试入口关闭，显示维护公告：\n{gonggao_text}')
        except Exception as e:
            # 期望时间内没有出现，则触发异常告警
            error = str(e)
            if in_range:
                locator = page.locator('//*[@class="maintenance" and contains(text(),"尊敬的用户")]')
                if locator.is_visible():
                    locatortext = locator.text_content()
                    print('元素为：',locatortext)
                    gonggao_text = '【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警'
                    email.send_email_gonggao('周边好生活商户平台', receiver_emails, error, gonggao_text)
                    print('【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警')
            elif not in_range:
                # 非开放时间，应看到维护公告，所以判断的是登录页面
                page.locator('.login__input').first.wait_for(state='visible')
                page.locator('//*[@class="login__action" and contains(text(),"登录")]').wait_for(state='visible')

                locator_class = page.locator('.login__input').first.get_attribute('class')
                print('get_attribute为：', locator_class)
                gonggao_text = '【error】非开放期间，测试环境入口可以访问，显示周边好生活商户页面，触发邮件告警'
                email.send_email_gonggao('周边好生活商户平台', receiver_emails, error, gonggao_text)
                print('【error】非开放期间，测试环境入口可以访问，显示周边好生活商户页面，触发邮件告警')
            elif current_date > end_date:
                page.locator('.login__input').first.wait_for(state='visible')
                page.locator('//*[@class="login__action" and contains(text(),"登录")]').wait_for(state='visible')
                print('【ok】一直开放期间，测试入口打开，显示周边好生活商户页面')