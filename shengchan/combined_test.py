import pytest
import datetime
import os
import re
import requests
from playwright.sync_api import sync_playwright
import time as time_module  # 重命名 time 模块，避免与 datetime.time 冲突
from postting import hanshu, email
from datetime import datetime, time

# 商户日期参数
def get_time_range_status():
    """获取当前时间是否在指定范围内"""
    # 获取当前时间
    current_time = datetime.now()
    current_date = current_time.date()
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
    # current_time_only = time(22, 30)
    in_time_range = start_time <= current_time_only <= end_time

    # 同时满足日期和时间条件
    in_range = in_date_range and in_time_range

    print(f'当前时间：{current_time.strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'日期范围：{start_date} 到 {end_date}')
    print(f'时间范围：{start_time} 到 {end_time}')
    print(f'是否在指定范围内：{in_range}')

    return in_range, current_time


@pytest.fixture(scope='session')
def context():
    # context 不再重建，但主动清除缓存：
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # 远程
        # browser = p.chromium.connect_over_cdp("http://36.134.146.39:9222", timeout=10000)
        # 只要 storage_state.json 里有 cookies/sessionStorage，就能保持登录
        context = browser.new_context(
            storage_state=r".\session\state.json",
            viewport={'width': 500, 'height': 800})

        # 禁用缓存 使用 route 禁缓存可以强制浏览器不使用缓存 ,放在session中禁缓存（每个请求都生效）每次请求都带 no-store ✔
        # context.route("**/*", lambda route: route.continue_(
        #     headers={**route.request.headers, "Cache-Control": "no-store","Pragma": "no-cache"},
        # ))

        yield context

        context.close()
        browser.close()


# 改为function,每一条def用例 都会执行一遍前置条件
@pytest.fixture(scope='function')
def page(context):
    # 每次新 page → 避免页面内容互相干扰 适合你测耗时
    page = context.new_page()
    page.set_default_timeout(9000)
    yield page
    page.close()


SEND_SMS_ALERT = True
receiver_emails = ['zcx0758@qq.com']

class Testjishi:
    # @pytest.mark.skip
    def test_homepage(self, page):
        page.goto("https://wap.js.10086.cn/hyl/content/super-market/market-index")
        page.wait_for_load_state('load')  # domcontentloaded
        page.goto("https://wap.js.10086.cn/hyl/content/super-market/market-index")
        print('页面标题: ', page.title())
        # 开始加载时间
        start_time = time_module.time()
        print('首页加载开始时间:', hanshu.time_dayin(start_time))
        page.wait_for_load_state('load')
        page.locator('.item-label').first.wait_for(state='attached')
        page.locator('.stat-item').first.wait_for(state='visible')
        page.locator('.van-image').first.wait_for(state='visible')
        page.locator('.recommend-goods-item__price').first.wait_for(state='visible')

        # 加载结束时间
        stop_time = time_module.time()
        print('首页加载结束时间:', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('首页加载耗时:', duration, 's')

        # 耗时邮件推送
        hanshu.email_qq(duration, '首页')

        # 自动生成日期文本
        # hanshu.with_haoshi(fr'.\report\{hanshu.time_text(time_module.time())}',
        #                    start_time, stop_time, duration)

        # excle耗时 .\report\excle_fengz.xlsx
        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='首页',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_AIdou(self, page):
        page.goto(
            'https://wap.js.10086.cn/hyl/content/super-market/ai-beans-zone?IU=NzcyNjQxNA&shortId=371&sources=AI%E8%B1%86%E4%BD%BF%E7%94%A8')

        start_time = time_module.time()
        print('AI豆加载开始时间:', hanshu.time_dayin(start_time))

        page.wait_for_load_state('load')
        # 因为AI豆的值是异步的值，元素很快会出现，但是值还没有出来
        page.wait_for_selector('//*[@class="value"]', state='visible')
        page.locator('.goodsItem__info__title').nth(0).wait_for(state='visible')
        page.get_by_role('tab').first.wait_for(state='visible')

        dayin_AIdou_value = page.locator('//*[@class="value"]').text_content()
        print('资产页内AI豆的值为:', dayin_AIdou_value)

        stop_time = time_module.time()
        print('AI豆加载结束时间:', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('AI豆资产页加载耗时:', duration, 's')

        # 耗时邮件推送
        hanshu.email_qq(duration, 'AI豆资产页')

        # hanshu.with_haoshi(r'.\report\jishi1.txt', 'AI豆', start_time, stop_time, duration)

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='AI豆',

                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_aigouquan(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/my-coupons?tabKey=coupon&IU=NzcyNjQxNA')

        start_time = time_module.time()
        print('爱购券加载开始时间:', hanshu.time_dayin(start_time))

        page.wait_for_load_state('load')
        page.locator('.couponTypeTabs__desc').nth(1).wait_for(state='visible')
        page.get_by_text('全部').wait_for(state='visible')
        page.locator('.couponTypeTabs__title').first.wait_for(state='visible')
        stop_time = time_module.time()
        print('爱购券加载结束时间:', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('爱购券加载耗时:', duration, 's')

        # 耗时邮件推送
        hanshu.email_qq(duration, '爱购券')

        # hanshu.with_haoshi(r'.\report\jishi1.txt', '爱购券', start_time, stop_time, duration)
        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='爱购券',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)
        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_vieworder(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/order-list')

        start_time = time_module.time()
        print('查订单加载开始时间:', hanshu.time_dayin(start_time))

        page.wait_for_load_state('load')
        # page.get_by_text('再来一单').first.wait_for(state='visible')
        # page.get_by_text('移动爱购商城').nth(0).wait_for(state='visible')
        page.locator('.footerButtons__item').first.wait_for(state='visible')
        page.locator('.orderItemFrom__name').first.wait_for(state='visible')
        page.locator('.van-image').nth(0).wait_for(state='visible')
        stop_time = time_module.time()
        print('查订单加载结束时间:', hanshu.time_dayin(stop_time))

        duration = round(stop_time - start_time, 3)
        print('查订单加载耗时:', duration, 's')

        # 耗时邮件推送
        hanshu.email_qq(duration, '我的订单页')

        # hanshu.with_haoshi(r'.\report\jishi1.txt', '查订单', start_time, stop_time, duration)

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='查订单',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)
        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_suhuima(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/standalone-pages/up-card')
        start_time = time_module.time()
        print('苏惠码开始加载时间:', hanshu.time_dayin(start_time))

        try:
            page.locator('.van-image__img').first.wait_for(state='visible')
            page.locator('.van-image__img').nth(1).wait_for(state='visible')
            page.wait_for_selector('.van-icon__image', state='attached')
            page.locator('.gridItem__text').nth(0).wait_for(state='attached')
        except Exception as e:
            print('苏惠码页校验异常---------------', e)
        stop_time = time_module.time()
        print('苏惠码结束加载时间:', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('苏惠码加载耗时:', duration, 's')

        # # 耗时邮件推送
        hanshu.email_qq(duration, '苏惠码')

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='苏惠码',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_quanyifudai(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/equity-pocket')
        page.wait_for_timeout(200)

        start_time = time_module.time()
        print('权益福袋开始加载时间:', hanshu.time_dayin(start_time))
        try:
            # 等待核心元素出现(（设置合理的 timeout，比如 20 秒）)
            page.wait_for_load_state('load')
            # page.wait_for_selector('.goodsItem__info',state='attached')
            page.wait_for_selector('(//*[@class="goodsItem__info"])[1]//*[@class="title"]', state='visible')
            page.locator('.van-image__img').first.wait_for(state='visible')
            page.wait_for_selector('.g-button__text', state='visible')

            stop_time = time_module.time()
            print('权益福袋结束加载时间:', hanshu.time_dayin(stop_time))
            success = True
            error = None
        except Exception as e:
            # 任何元素等待超时或页面元素错误，都会进入这里
            stop_time = time_module.time()  # 依然记录结束时间，用于计算总耗时
            success = False
            print(f'【ERROR】页面元素加载异常/元素不存在，错误的信息：{str(e)}')
            error = str(e)
        duration = hanshu.duration_time(stop_time, start_time)
        print('权益福袋加载耗时:', duration, 's')

        # # 耗时邮件推送
        hanshu.email_qq(duration,'权益福袋页')

        timestamp = time_module.strftime('%Y%m%d %H%M%S')
        # 截图
        # page.screenshot(path=os.path.join('screenshot',f'{timestamp}.png'))

        # 处理异常 判断权益福袋广告弹窗
        try:
            guanggao_tanchuang = page.locator('//i[@role="button"]')
            # 判断首页弹窗
            if guanggao_tanchuang.count() > 0:
                guanggao_tanchuang.click()
            else:
                pass
                # print('没弹窗')
        except Exception as e:
            # 创建 screenshot 目录（防止报错）
            os.makedirs('../screenshot', exist_ok=True)
            page.screenshot(path=os.path.join('../screenshot', f'{timestamp}.png'))
            print('权益福袋页弹窗广告去定位异常---------------------', e)

        # hanshu.with_haoshi(r'.\report\jishi1.txt', '权益福袋', start_time, stop_time, duration)

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='权益福袋',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_wode(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/mine-index')
        start_time = time_module.time()
        print('我的页开始加载时间：', hanshu.time_dayin(start_time))
        page.wait_for_load_state('load')
        # 全部
        page.wait_for_selector('.van-image', state='visible')
        page.locator('.gridMenu__item__text').first.wait_for(state='visible')
        page.locator('.grid__value').first.wait_for(state='visible')
        page.locator('.gridMenu__item').first.wait_for(state='attached')
        # 微信
        # page.locator('.gridMenu__text').first.wait_for(state='visible')
        # page.locator('.gridMenu__icon van-icon').first.wait_for(state='visible')

        stop_time = time_module.time()
        print('我的页结束加载时间', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('我的页加载耗时：:', duration, 's', )

        # 耗时邮件推送
        hanshu.email_qq(duration, '我的页')
        # hanshu.with_haoshi(r'.\report\jishi1.txt', '我的页', start_time, stop_time, duration)

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='我的页',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_goodsdetail(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/goods-detail?IU=NzcyNjQxNA&goodsId=502&skuId=3702')

        start_time = time_module.time()
        print('商品详情加载开始时间：', time_module.strftime('%Y-%m-%d %H:%M:%S', time_module.localtime(start_time)))

        page.wait_for_load_state('load')
        try:
            # page.locator('.component-floor-header-default__title').first.wait_for(state='visible')
            page.wait_for_selector('.component-floor-header-default__title', state='attached')
            page.wait_for_selector('.buttonText', state='visible')
            page.wait_for_selector('.skuPicItem', state='attached')
            page.wait_for_selector('.goods-base-info__name', state='visible')

            stop_time = time_module.time()
            print('商品详情页加载结束时间：', hanshu.time_dayin(stop_time))
            success = True
            error = None
        except Exception as e:
            stop_time = time_module.time()
            print('商品详情页加载结束时间：', hanshu.time_dayin(stop_time))
            print(f'【error】页面加载异常/没有此元素：{str(e)}')
            success = False
            error = str(e)

        duration = hanshu.duration_time(stop_time, start_time)
        print('商品详情加载耗时：:', duration, 's', )

        # 耗时邮件推送
        hanshu.email_qq(duration,'商品详情页')

        # hanshu.with_haoshi(r'.\report\jishi1.txt','商品详情页', start_time, stop_time, duration)
        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='商品详情页',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)

        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_zhenxuan(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/standalone-pages/zx-zone?IU=NzcyNjQxNA&shortId=3NN')

        start_time = time_module.time()
        print('臻选专区页加载开始时间：', time_module.strftime('%Y-%m-%d %H:%M:%S', time_module.localtime(start_time)))

        page.wait_for_load_state('load')
        page.locator('.plan-banner-swiper').first.wait_for(state='visible')
        page.wait_for_selector('//*[@class="title"]', state='visible')
        # page.wait_for_selector('.zx-goods-item__header__title', state='visible')
        # 打印前5
        locater = page.locator('//*[@class="van-image"]')
        locater.first.wait_for(state='visible')
        count = min(locater.count(), 5)
        for i in range(count):
            item = locater.nth(i)
            item.wait_for(state='visible')

        stop_time = time_module.time()
        print('臻选专区页加载结束时间：', hanshu.time_dayin(stop_time))

        duration = hanshu.duration_time(stop_time, start_time)
        print('臻选专区页加载耗时:', duration, 's', )

        # 耗时邮件推送
        hanshu.email_qq(duration, '臻选页面')

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='臻选专区',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)
        page.wait_for_timeout(3000)

    # @pytest.mark.skip
    def test_fenlei(self, page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index')
        page.wait_for_load_state('load')
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/classification?IU=NzcyNjQxNA')

        start_time = time_module.time()
        print('分类页加载开始时间：', hanshu.time_dayin(start_time))
        page.wait_for_load_state('load')
        # 分类前三
        # page.wait_for_selector('//*[@class="goodsItem"]', state='visible')
        # hanshu.zhiding_xianshi(page, '//*[@class="goodsItem"]', 3)

        page.wait_for_selector('//*[@class="van-image__img"]', state='visible')
        hanshu.zhiding_xianshi(page, '//*[@class="van-image__img"]', 3)

        page.wait_for_selector('//*[@class="title"]', state='visible')
        hanshu.zhiding_xianshi(page, '//*[@class="title"]', 3)

        stop_time = time_module.time()
        print('分类页加载结束时间：', hanshu.time_dayin(stop_time))
        duration = hanshu.duration_time(stop_time, start_time)
        print('分类页加载耗时：:', duration, 's', )

        hanshu.email_qq(duration, '分类页')

        hanshu.excle_haoshi(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                            title='分类页',
                            start_time=start_time,
                            stop_time=stop_time,
                            duration=duration)
        page.wait_for_timeout(3000)

class TestJieKou:
    '''接口'''
    # @pytest.mark.skip
    def test_huodong_jiekou(self, page):

        r = requests.get('https://go.10086.cn/hyl/yxhd/yxwap/getLotteryAct?actNum=WJDC000004632g1a3q8')
        print(r.status_code)
        page.wait_for_timeout(500)
        # 打印响应返回 josn格式的
        # print(r.json())
        # 把返回赋值給一个对象
        result = r.json()

        stop_time = time_module.time()
        print('活动接口开始时间', hanshu.time_dayin(stop_time))

        if SEND_SMS_ALERT == True and r.status_code == 200 and result['code'] == "1" and result["data"][
            "act_num"] == "WJDC000004632g1a3q8":
            print("【OK】 接口返回成功，无需告警。")

        elif SEND_SMS_ALERT == True and (r.status_code != 200 or result['code'] != "1" or result["data"][
            "act_num"] != "WJDC000004632g1a3q8"):

            print('【WARNING】接口返回失败，触发邮件告警')
            email.send_email_jiekou(page_name='活动接口', receiver_emails=receiver_emails, reponse=result)

        elif SEND_SMS_ALERT == False and r.status_code == 200 and result['code'] == "1" and result["data"][
            "act_num"] == "WJDC000004632g1a3q8":
            print("【OK】 接口返回成功，g无需告警。")
        else:
            print(f'未匹配成功{r.status_code},消息返回{result}')
        # hanshu.email_qq_jiekou(page_name='活动接口',
        #                        jiaoyan1=r.status_code,
        #                        value1=200,
        #                        jiaoyan2=result['code'],
        #                        value2="1",
        #                        result=result)

        assert r.status_code == 200
        # 通过pytest自带的 assert校验 校验 返回对应的字段值
        assert result['code'] == "1"
        assert result["data"]["act_num"] == "WJDC000004632g1a3q8"

        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                   title='活动接口',
                                   stop_time=time_module.time())
        print('活动接口执行成功')
        page.wait_for_timeout(500)

    # @pytest.mark.skip
    def test_PCP_jiekou(self, page):
        json_data = {
            "SYSTEMINFO":
                {
                    "SYSTEMID": "100104",
                    "ASKACC": "yishiTeng",
                    "ASKPWD": "nnk5GJmwPyb7I5MMX09Wjw=="
                },
            "ACKVALUE":
                {
                    "getAccessTokenPro":
                        {
                            "grant_type": "client_credentials",
                            "scope": "read",
                            "client_secret": "vswnoJQIkzZkDwF",
                            "client_id": "NRPT_YST"
                        }
                },
            "INTERFACEINFO":
                {
                    "USERIPADDR": "127.0.0.1",
                    "USERPHONE": "15999999999",
                    "BUSINESSNUM": "DEL710125-HQTOKENJK",
                    "CALLDATE": "20250423101920594"
                }
        }
        r = requests.post('https://go.10086.cn:49002/cpnlzx/pc_openapi/js_unip/xwunip.action', json=json_data)
        page.wait_for_timeout(500)

        result = r.json()

        stop_time = time_module.time()
        print('PCP接口开始时间', hanshu.time_dayin(stop_time))

        if SEND_SMS_ALERT == True and r.status_code == 200 and result['SYSTEMINFO']['SYSTEMID'] == "100104":
            print("【OK】 接口返回成功，无需告警。")

        elif SEND_SMS_ALERT == True and (r.status_code != 200 or result['SYSTEMINFO']['SYSTEMID'] != "100104"):
            print('【WARNING】接口返回失败，触发邮件告警')
            email.send_email_jiekou(page_name='PCP接口', receiver_emails=receiver_emails, reponse=result)

        elif SEND_SMS_ALERT == False and r.status_code == 200 and result['SYSTEMINFO']['SYSTEMID'] == "100104":
            print("【OK】 接口返回成功，g无需告警。")
        else:
            print(f'未匹配成功{r.status_code},消息返回{result}')

        assert r.status_code == 200
        assert result['SYSTEMINFO']['SYSTEMID'] == "100104"

        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                   title='PCP接口',
                                   stop_time=stop_time)
        print('PCP接口执行成功')
        page.wait_for_timeout(500)

    # @pytest.mark.skip
    def test_shanghu_jiekou(self, page):
        json_data = {
            "public": {
                "reqTime": "20260107145152",
                "reqId": "123456"
            },
            "data": {
                "mobile": "17805148596"
            }
        }
        r = requests.post(
            'https://wap.js.10086.cn/dicp/mall-gatewayPROD/api/v1/goods/zcDialOrder/openapi/queryMobileTenant?client_id=jfsd9y7gu&sign=0e2dc0c000b09bf398036e909866c1925b5f534e',
            json=json_data)
        page.wait_for_timeout(500)

        result = r.json()

        stop_time = time_module.time()
        print('商户接口开始时间', hanshu.time_dayin(stop_time))

        if SEND_SMS_ALERT == True and r.status_code == 200 and result['message'] == "操作成功":
            print("【OK】 接口返回成功，无需告警。")

        elif SEND_SMS_ALERT == True and (r.status_code != 200 or result['message'] != "操作成功"):
            print('【WARNING】接口返回失败，触发邮件告警')
            email.send_email_jiekou(page_name='商户接口', receiver_emails=receiver_emails, reponse=result)

        elif SEND_SMS_ALERT == False and r.status_code == 200 and result['message'] == "操作成功":
            print("【OK】 接口返回成功，g无需告警。")
        else:
            print(f'未匹配成功{r.status_code},消息返回{result}')

        assert r.status_code == 200
        assert result['message'] == "操作成功"

        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                   title='商户接口',
                                   stop_time=stop_time)
        # print('商户接口执行成功')
        page.wait_for_timeout(500)

    # @pytest.mark.skip
    def test_gonggao_jiekou(self, page):

        parms = {
            "actNum": "MEMBER_JSRH"
        }
        r = requests.get('https://wap.js.10086.cn/hyl/content/provider-content/needDx/getNotice', params=parms)
        page.wait_for_timeout(1000)
        result = r.json()

        stop_time = time_module.time()
        print('公告接口结束时间：', hanshu.time_dayin(stop_time))

        if SEND_SMS_ALERT == True and r.status_code == 200 and '系统升级通知' in result['data']['serverStatusDto'][
            'act_message']:
            print("【OK】 接口返回成功，无需告警。")

        elif SEND_SMS_ALERT == True and (r.status_code != 200 or '系统升级通知' not in
                                         result['data']['serverStatusDto']['act_message']):
            print('【WARNING】接口返回失败，触发邮件告警')
            email.send_email_jiekou(page_name='公告接口', receiver_emails=receiver_emails, reponse=result)

        elif SEND_SMS_ALERT == False and r.status_code == 200 and '系统升级通知' in result['data']['serverStatusDto'][
            'act_message']:
            print("【OK】 接口返回成功，g无需告警。")
        else:
            print(f'未匹配成功{r.status_code},消息返回{result}')

        assert r.status_code == 200
        assert result['data']['serverStatusDto']['act_start_time']
        assert '系统升级通知' in result['data']['serverStatusDto']['act_message']
        # assert resule['data']['serverStatusDto']['act_message'].startswith('系统升级通知')
        # print(resule['data']['serverStatusDto']['act_message'])

        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                   title='公告接口',
                                   stop_time=stop_time)
        # print('公告接口执行成功')
        page.wait_for_timeout(500)

@pytest.mark.skip
class TestGongGao:
    '''商户公告'''
    #@pytest.mark.skip
    def test_rwxshanghu(self, page):
        in_range, current_time = get_time_range_status()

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
                # 不在指定日期和时间范围内执行  应看到公告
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
                    print('元素为：',locatortext)
                    gonggao_text = '【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警'
                    email.send_email_gonggao('任我选商户管理系统', receiver_emails, error, gonggao_text)
                    print('【error】开放期间，测试环境入口关闭，显示维护公告，触发邮件告警')
            else:
                # 非开放时间，应看到维护公告，所以判断的是登录页面
                page.get_by_text('登录').first.wait_for(state='visible')
                page.wait_for_selector('.el-input-group__append', state='visible')
                locator_type = page.locator('//*[@type="text"]').first.get_attribute('type')
                print('get_attribute为：',locator_type)
                gonggao_text = '【error】非开放期间，测试环境入口可以访问，显示任我选商户页面，触发邮件告警'
                email.send_email_gonggao('任我选商户管理系统', receiver_emails, error, gonggao_text)
                print('【error】非开放期间，测试环境入口可以访问，显示任我选商户页面，触发邮件告警')
        stop_time = time_module.time()
        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                    title='任我选商户',
                                    stop_time=stop_time)
        page.wait_for_timeout(500)

    #@pytest.mark.skip
    def test_zbhsh_shanghu(self, page):
        in_range, current_time = get_time_range_status()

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
            else:
                # 非开放时间，应看到维护公告，所以判断的是登录页面
                page.locator('.login__input').first.wait_for(state='visible')
                page.locator('//*[@class="login__action" and contains(text(),"登录")]').wait_for(state='visible')

                locator_class = page.locator('.login__input').first.get_attribute('class')
                print('get_attribute为：', locator_class)
                gonggao_text = '【error】非开放期间，测试环境入口可以访问，显示周边好生活商户页面，触发邮件告警'
                email.send_email_gonggao('周边好生活商户平台', receiver_emails, error, gonggao_text)
                print('【error】非开放期间，测试环境入口可以访问，显示周边好生活商户页面，触发邮件告警')
        stop_time = time_module.time()
        hanshu.excle_haoshi_jiekou(filename=r'C:\Users\zcx\Desktop\ribaoshuju.xlsx',
                                    title='周边好生活商户',
                                    stop_time=stop_time)
        page.wait_for_timeout(500)