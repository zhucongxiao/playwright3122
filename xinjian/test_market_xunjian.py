import os.path
import datetime
import time

import pytest
from playwright.sync_api import sync_playwright, expect
from postting import hanshu
from pathlib import Path
# if __name__ == '__main__':
#     pytest.main(['-vs', './test_shouyejishi.py'])  # 推荐添加 -s 查看 print 输出
BASE_DIR = Path(__file__).resolve().parent
TRACE_DIR = BASE_DIR.parent / 'tracing'
TRACE_DIR.mkdir(exist_ok=True)

@pytest.fixture(scope="class", autouse=True)
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False,slow_mo=500)

        # storage_state=r".\session\state.json"
        # content = browser.new_context(viewport={'width': 500, 'height': 800})
        content = browser.new_context(viewport={'width': 430, 'height': 700},
                                      storage_state=r".\session\state.json")
        # 启动trace
        content.tracing.start(snapshots=True,screenshots=True, sources=True)

        page = content.new_page()
        page.set_default_timeout(15000)
        # 登录
        # page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index')
        # page.wait_for_selector('//input[@placeholder="输入手机号码"]',state='visible')
        # page.get_by_role("textbox", name="输入手机号码").fill("15961291352")
        # page.get_by_role("textbox", name="输入验证码").fill("291352")
        # page.get_by_role("checkbox", name=" 使用手机号码登录并同意《隐私政策》").click()
        # page.get_by_role("button", name="登录").click()
        # page.locator("text=AI豆").is_visible()
        yield page

        ts = time.strftime("%Y%m%d_%H%M%S")
        trace_path = TRACE_DIR / f'trace_{ts}.zip'
        content.tracing.stop(path=str(trace_path))

        content.close()
        browser.close()

class TestMarketXunjian:
    # 苏慧码\资产页...
    start_time = time.time()
    print('运行开始时间：',time.strftime('%Y-%m-%d %H:%M:%S',time.localtime()))
    # @pytest.mark.skip
    def test_sy_shmzic(self,page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index')
        page.wait_for_load_state('networkidle')
        # 苏慧码页面
        # page.goto('https://wap.js.10086.cn/hyl/content/standalone-pages/up-card')
        suhuima = page.locator('//*[@class="home-header__suhuima"]')
        suhuima.wait_for(state='visible')
        suhuima.click()
        print('进入苏慧码页面')
        try:
            page.wait_for_selector('//*[@class="van-icon__image"]',state='visible')
            page.locator('.discountTag__content__source').first.wait_for(state='visible')
            page.locator('//*[@class="logo van-image"]').first.wait_for(state='visible')
            print('元素属性等待正常')
        except Exception as e:
            print('元素属性等待异常',e)
        # 定位广告弹窗
        try:
            dayin = page.locator(
                '//*[@class="van-icon van-icon-cross van-popup__close-icon van-popup__close-icon--top-right"]')
            dayin.wait_for(state='visible')
            if dayin.is_visible():
                dayin.click()
                print('点击X 关闭弹窗')
                page.wait_for_timeout(1000)
        except Exception as e:
            print('苏慧码弹窗位置 出现异常',e)
        # 苏慧码截图
        # page.screenshot(path=os.path.join('xunjian_screent',f'suhuma{start_time}.png'))

    # @pytest.mark.skip
    def test_sy_zichanqu(self,page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index')
        page.wait_for_load_state('load')
        try:
            #AI豆
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/ai-beans-zone?IU=NzcyNjQxNA&shortId=371&sources=AI%E8%B1%86%E4%BD%BF%E7%94%A8&t=1770824148393')
            page.wait_for_selector('//*[@class="value"]',state='visible')
            page.wait_for_selector('//*[@class="van-tab__text" and contains(text(),"热销")]',state='visible')
            print('进入AI豆页面正常')
            mingxi = page.locator('.g-button__text',has_text='明细')
            mingxi.wait_for(state='visible')
            mingxi.click()
            print('进入明细页')
            page.wait_for_timeout(1000)
            print('明细页正常')
            page.goto(
                'https://wap.js.10086.cn/hyl/content/super-market/ai-beans-zone?IU=NzcyNjQxNA&shortId=371&sources=AI%E8%B1%86%E4%BD%BF%E7%94%A8&t=1770824148393')

            page.wait_for_selector('//*[@class="van-tab__text" and contains(text(),"视频会员")]', state='visible')

            locator = page.locator('//*[@class="van-tab__text"]')
            # 指定循环标签
            count = min(locator.count(), 10)
            for i in range(count):
                locator.nth(i).click()
                print(locator.nth(i).inner_text())
                page.wait_for_timeout(500)

            # 爱购券、红包、福金-----------------------------
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/my-coupons?tabKey=coupon&IU=NzcyNjQxNA')
            print('开始进入爱购券')
            dhq = page.locator(
                '//*[@class="option-group__item__info__title radioBox__info__title" and contains(text(), "兑换券")]')
            dhq.wait_for(state='visible')
            dhq.click()
            page.wait_for_load_state('networkidle')
            page.wait_for_timeout(500)
            print('兑换券')
            page.get_by_text("优惠券").click()
            page.wait_for_load_state('networkidle')
            page.wait_for_timeout(500)
            print('优惠券')
            # 红包
            page.get_by_text("红包").click()
            page.wait_for_timeout(500)
            page.locator('.jyRedPacketList__subtitle').first.wait_for(state='visible')
            page.wait_for_load_state('networkidle')
            print('红包')
            page.get_by_text("使用记录").click()
            page.wait_for_timeout(500)
            page.wait_for_selector('(//*[@class="van-pull-refresh"])[2]//*[@class="jyRedPacketList__subtitle"]', state='visible')
            page.get_by_text("发放记录").click()
            page.wait_for_timeout(500)
            page.wait_for_selector('//*[contains(text(), "+¥")]', state='visible')
            # 福金
            page.get_by_text("福金").click()
            print('福金')
            page.wait_for_timeout(500)
            page.get_by_text("已使用").click()
            page.wait_for_timeout(500)
            dayin = page.locator('(//*[@class="itemTop itemTop--used"])[1]//*[@class="itemTop__value"]').inner_text()
            print('已使用福金额度：', dayin)

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/my-coupons?tabKey=jyRedPacket&IU=NzcyNjQxNA')
            locator = page.locator('.jyRedPacketList__amount').first
            locator.wait_for(state='visible')
            print('红包最近发放额度：', locator.inner_text())
        except Exception as e:
            print('ai豆、爱购券、红包、福金可能存在异常的报错：',e)

    # @pytest.mark.skip
    def test_sy_cdd(self,page):
        page.goto("https://wap.js.10086.cn/hyl/content/super-market/market-index")
        page.wait_for_load_state('load')
        # 查看订单-----------
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/order-list?IU=NzcyNjQxNA')
        print('进入查看订单页-----')
        try:
            # 等待查看详情
            locator = page.locator('.g-button__text', has_text='再来一单').first
            locator.wait_for(state='visible')
            locator.click()
            page.wait_for_selector('//*[text()="立即购买"]', state='visible')
            page.go_back()
            print('返回上一页')
            page.get_by_text("待支付").click()
            print('待支付页面-------')
            page.wait_for_timeout(1000)
            page.locator('//*[contains(text(),"待核销")]').click()
            print('待核销页面-------')
            page.locator('.g-button__text', has_text='再来').wait_for(state='visible')
            page.locator('.g-button__text', has_text='再来').click()
            print('进入商品详情页---------')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/order-list?IU=NzcyNjQxNA')
            print('返回我的订单页')
            # 查看详情
            page.locator('.skuName').nth(0).wait_for(state='visible')
            page.locator('.skuName').nth(1).click()
            print('进入订单详情页')
            page.wait_for_selector('.copyBox__action')
            page.locator('.copyBox__action').click()
            print('点击复制------------------')
            page.wait_for_timeout(1000)
            page.wait_for_selector('//*[contains(text(),"展开")]', state='visible')
            page.locator('//*[contains(text(),"展开")]').click()
            page.wait_for_selector('//*[contains(text(),"订单编号")]', state='visible')
            page.locator('//*[contains(text(),"收起")]').click()
            print('商品详情页 收起-----------------')
            print('test_sy_shmzc 执行结束')
        except Exception as e:
            print('查看订单可能存在异常的报错：', e)

    # 金刚区:权益福袋
    # @pytest.mark.skip
    def test_sy_jgq(self,page):
        # 金刚区
        # 权益福袋页面功能-----------
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index',wait_until='load')
        # 推荐权益
        try:
            hanshu.tuijian(page,'.ai-guide__close-icon')
        except Exception as e:
            print('首页推荐弹窗',e)
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/equity-pocket',wait_until='networkidle')

        # 广告
        try:
            fudaigg = page.locator(
                '//*[@class="van-icon van-icon-cross van-popup__close-icon van-popup__close-icon--top-right"]')
            fudaigg.wait_for(state='visible',timeout=3000)
            if fudaigg.is_visible():
                fudaigg.click()
            else:
                print('没有这个广告')
                pass
        except Exception as e:
            print('没有这个广告弹窗：',e)

        try:
            #推荐权益----------------
            hanshu.tuijian(page,'.ai-guide__close-icon')

            dayin = page.locator('(//*[@class="option-group__item__info__title radioBox__info__title"])//*[contains(text(),"视频")]')
            dayin.wait_for(state='visible')
            dayin.click()
            print('标题名称:',dayin.inner_text())

            # 进入商品详情页
            page.wait_for_selector('(//*[@class="g-button__text"])[1]')
            page.locator('(//*[@class="g-button__text"])[2]').click()
            print('点击去兑换/立即购买按钮')
            page.wait_for_timeout(1000)
            page.go_back()

            #推荐权益----------------
            hanshu.tuijian(page,'.ai-guide__close-icon')

            hanshu.all_element_xianshi(page=page, locator='(//*[@class="van-image__img"])')
            dayin=page.locator('//*[@class="van-image__img"]').first
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入商品详情页---')
            locator = page.locator('//*[@class="goods-base-info__name"]')
            locator.wait_for(state='visible')
            print('商品详情页为:',locator.inner_text())
            # 返回上一级,权益福袋页
            page.go_back()

            #推荐权益----------------
            hanshu.tuijian(page,'.ai-guide__close-icon')

            page.locator('//*[@class="option-group__item__info radioBox__info"]').first.wait_for(state='visible')
            locator = page.locator('//*[@class="option-group__item__info radioBox__info"]')
            count = min(locator.count(),8)
            for i in range(count):
                locator.nth(i).click()
                print('标题名称:',locator.nth(i).inner_text())
                page.wait_for_selector('(//*[@class="g-button__text"])[2]')

            # 全部筛选
            page.locator('//*[contains(text(),"全部筛选")]').click()
            print('点击全部筛选')
            page.locator('//*[contains(text(),"音乐会员")]').click()
            page.wait_for_timeout(1000)
            page.locator('//*[contains(text(),"确定")]').click()
            page.wait_for_selector('(//*[@class="g-button__text"])[1]')
            print('类型筛选确定')
            # 点击价格
            page.locator('(//*[@class="sortTabItem"])[1]').click()
            page.wait_for_timeout(1000)
            print('点击价格')
            page.locator('(//*[@class="sortTabItem"])[1]').click()
            page.wait_for_timeout(1000)
            page.locator('//*[@class="van-icon van-icon-arrow-left"]').click()
            print('test_sy_jgq：执行结束----')
        except Exception as e:
            print('权益福袋报错：',e)

    # 20区金刚区:流量礼包\五折够\...
    # @pytest.mark.skip
    def test_sy_jgq_2(self,page):
        try:
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='networkidle')
            # 推荐权益
            hanshu.tuijian(page,'.ai-guide__close-icon')
            # 流量礼包
            dayin = page.locator('//*[@class="item-label" and contains(text(),"流量礼包")]')
            dayin.wait_for(state='visible')
            dayin.click()
            page.locator('//*[@class="goodsBox__header"]').wait_for(state='visible')
            print('打印标题：',page.locator('//*[@class="goodsBox__header"]').inner_text())
            page.locator('//*[@class="dialog__close"]').click()

            # 五折购1款
            wuzhe = page.locator('//*[@class="item-label" and contains(text(),"五折购1款")]')
            wuzhe.wait_for(state='visible')
            wuzhe.click()
            dayin = page.locator('(//*[@class="goodsItem"])[1]//*[@class="textBox__text"]')
            dayin.wait_for(state='visible')
            print('展示商品到手价字段：',dayin.inner_text())
            # 进入此商品详情页
            dayin.click()
            print('从五折购进入商品详情页---')
            print("商品名称：",page.locator('.goods-base-info__name').inner_text())
            page.locator('//*[@class="buttonText"]').wait_for(state='visible')
            print(page.locator('//*[@class="buttonText"]').text_content())
            page.wait_for_timeout(1000)

            page.go_back()
            print('返回上一级------')
            page.wait_for_load_state('networkidle')
            page.go_back()
            page.wait_for_load_state('networkidle')
            print('返回上一级------')

            # 推荐权益
            hanshu.tuijian(page,'.ai-guide__close-icon')
            # 进入请你超值页面
            page.locator('//*[contains(text(),"请你超值")]').wait_for(state='visible')
            page.locator('//*[contains(text(),"请你超值")]').click()
            page.locator('(//*[@class="activityList__time"])[1]').wait_for(state='visible')
            print('进入请你超值领')
            # 进入活动页面
            page.locator('(//*[@class="activityList__img"])[1]').click()
            page.wait_for_load_state('networkidle')
            page.go_back()
            page.wait_for_load_state('networkidle')
            print('进入其他活动页面')
            page.locator('(//*[@class="van-tab__text"])[2]').click()
            page.wait_for_timeout(1000)
        except Exception as e:
            print('请你超值领 页面报错：',e)

        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='networkidle')
        try:
            # 推荐权益
            hanshu.tuijian(page,'.ai-guide__close-icon')
            # 移动臻选------------------------
            page.locator('//*[@class="item-label" and contains(text(),"移动臻选")]').wait_for(state='visible')
            page.locator('//*[@class="item-label" and contains(text(),"移动臻选")]').click()
            page.wait_for_load_state("networkidle")
            print('进入移动臻选页面')
            page.wait_for_timeout(2000)

            # 滑动页面  Y轴
            print('滑动页面----')
            page.mouse.wheel(0,500)
            page.wait_for_timeout(1000)

        except Exception as e:
            print('移动臻选页面报错：',e)

    # @pytest.mark.skip
    def test_sy_jgq_sp(self,page):
        try:
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            # 推荐权益
            hanshu.tuijian(page,'.ai-guide__close-icon')

            page.locator('//*[@class="item-label" and contains(text(),"移动臻选")]').wait_for(state='visible')
            # 金刚区20几个活动------------------------------------------------------------
            page.locator('//*[contains(text(),"潮玩娱乐")]').wait_for(state='visible')
            page.locator('//*[contains(text(),"潮玩娱乐")]').click()
            page.wait_for_load_state('networkidle')
            # page.locator('//*[@class="tab-item active"]').wait_for(state='visible')
            page.wait_for_timeout(2000)
            print('潮玩娱乐')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            # 推荐权益
            hanshu.tuijian(page, '.ai-guide__close-icon')

            page.locator('//*[contains(text(),"美食福利")]').click()
            # page.locator('(//*[@class="comp-wrapper pic-comp-wrapper"])[5]').wait_for(state='visible')
            page.wait_for_load_state(state='load')
            page.wait_for_timeout(2000)
            print('美食福利')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            # 推荐权益
            hanshu.tuijian(page, '.ai-guide__close-icon')

            page.locator('//*[contains(text(),"宠物服务")]').click()
            # page.locator('(//*[@class="tab-item"])[1]').wait_for(state='visible')
            page.wait_for_load_state(state='networkidle')
            page.wait_for_timeout(2000)
            print('宠物服务')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            # 推荐权益
            hanshu.tuijian(page, '.ai-guide__close-icon')

            page.locator('//*[contains(text(),"车主服务")]').click()
            page.wait_for_load_state('networkidle')
            print('车主服务')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            # 推荐权益
            hanshu.tuijian(page, '.ai-guide__close-icon')

            page.locator('//*[contains(text(),"健康管理")]').click()
            # page.locator('(//*[@class="comp-wrapper pic-comp-wrapper"])[1]').wait_for(state='visible')
            page.wait_for_load_state('networkidle')
            page.wait_for_timeout(2000)
            print('健康管理')

            hanshu.jgq_all(page,locator='//*[contains(text(),"旅游出行")]',
                           locator_wait='(//*[@class="c-picture"])[1]',
                           quanyi_name='旅游出行')

            # 亲子教育，----封装的函数调用方法----------------
            # hanshu.jgq_all(page,locator='//*[contains(text(),"亲子教育")]',
            #                locator_wait='(//*[@class="comp-wrapper pic-comp-wrapper"])[1]',quanyi_name ='亲子教育')

            hanshu.jgq_all(page,locator='//*[contains(text(),"电影娱乐")]',
                           locator_wait='//*[@class="myOrder_text"]',
                           quanyi_name='电影娱乐')

            hanshu.jgq_all(page,locator='//*[contains(text(),"衣物洗护")]',
                           locator_wait='(//*[@class="c-map"])[1]',
                           quanyi_name='衣物洗护')

            hanshu.jgq_all(page,locator='//*[contains(text(),"权益豆")]',
                           locator_wait='(//*[@class="content"])[1]',
                           quanyi_name='权益豆')

            hanshu.jgq_all(page,locator='//*[contains(text(),"点外卖")]',
                           locator_wait='(//*[@class="c-map"])[2]',
                           quanyi_name='点外卖')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')
            print('进入首页----')
            page.wait_for_timeout(2000)
            hanshu.tuijian(page, '.ai-guide__close-icon')
            # 会员专区
            page.locator('(//*[@class="van-image"])[1]').wait_for(state='visible')
            page.locator('(//*[@class="van-image"])[1]').click()
            page.wait_for_load_state('networkidle')
            print('进入会员专区页')

            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')

            # 推荐权益
            hanshu.tuijian(page, '.ai-guide__close-icon')

            #商户-----------------
            hanshu.jgq_all(page,locator='//*[contains(text(),"商超优惠")]',
                           locator_wait='(//*[@class="grid_mcc"]//*[@class="banner_img"])[1]',
                           quanyi_name='商超优惠')

            # 优惠商户模块显示
            page.locator('(//*[@class="grid_mcc"]//*[@class="banner_img"])[1]').wait_for(state='visible')
            try:
                dayin= page.locator('//*[@class="iconfont icon_sizeup_01 icon-a-21"]')
                page.wait_for_timeout(1000)
                dayin.wait_for(state='visible')
                if dayin.count() > 0:
                    page.locator('//*[@class="iconfont icon_sizeup_01 icon-a-21"]').click()
                    print('关闭广告')
                else:
                    print('商超优惠页面 没有广告呦--------')
            except Exception as e:
                print('商超优惠页面有异常出现：',e)
            # 右侧按钮
            page.locator('//*[@aria-label="Next slide"]').click()
            print('点击右侧按钮')
            page.wait_for_timeout(1000)
            # 左侧按钮
            page.locator('//*[@aria-label="Previous slide"]').click()
            print('点击左侧按钮')
            page.wait_for_timeout(1000)
            # 滑动页面 Y轴
            page.mouse.wheel(0,500)
            print('滑动页面')
            page.wait_for_timeout(1000)
            # 更多 收起
            page.locator('(//*[@class="grid_mcc"])[2]//*[@class="more_title "]').click()
            page.wait_for_timeout(1000)
            page.locator('(//*[@class="grid_mcc"])[2]//*[@class="more_title_01"]').click()
            print('更多/收起功能')
            page.wait_for_selector('//*[@class="mcc_twotitle" and contains(text(),"附近门店")]',state='visible')

            hanshu.jgq_all(page,locator='//*[contains(text(),"港澳专区")]',
                           locator_wait='//*[@class="pictureGoodsOrderComp"]',
                           quanyi_name='港澳专区')
            try:
                hanshu.jgq_all(page,locator='//*[contains(text(),"随心特惠")]',
                           locator_wait='//*[@class="van-pull-refresh"]', quanyi_name='随心特惠')
            except Exception as e:
                print('可能因为图片,如果能跳转显示则没问题:,',e)

            hanshu.jgq_all(page,locator='//*[contains(text(),"本地生活")]',
                           locator_wait='//*[@class="active_nav nav_text"]',
                           quanyi_name='本地生活')

            page.locator('(//*[@class="flex_row_center_center combine3"])[1]').wait_for(state='visible')
            # 趣看世界--------------
            hanshu.jgq_all(page,locator='//*[contains(text(),"趣看视界")]',
                           locator_wait='//*[@class="van-tab__text" and  contains(text(),"热剧")]', quanyi_name='趣看视界')

            # 点击收藏:第一种方法
            mingc = page.locator('(//*[@class="videoInfo__title"])[1]')
            print('播放的视频标题：',mingc.inner_text())
            like1 = page.locator('(//*[@class="videoData"])[2]/li[1]')
            like1.is_visible()
            page.wait_for_timeout(1000)
            like1.click()
            print(like1.inner_text())
            page.wait_for_timeout(1000)
            # 第二种点击喜欢方法
            # '''
            # # # 第二种方法----------------
            # # # 先拿到到所有列表
            # # like_all = page.locator('//*[@class="videoData"]')
            # # # 获取前 5 条（如果不足 5 条就取全部）
            # # count = min(like_all.count(), 5)
            # # for i in range(count):
            # #     like_kong = page.locator(f'(//*[@class="van-icon van-icon-like"])[{i + 1}]')
            # #     like_dian = page.locator(f'(//*[@class="van-icon van-icon-like videoBehaviorFlag"])[{i + 1}]')
            # #     try:
            # #         # like_kong.is_visible() #if判断中可以加元素属性显示 and get_attribute('class')一起写,也可以单独写
            # #         if like_kong.is_visible() and like_kong.get_attribute('class') == 'van-icon van-icon-like':
            # #             page.wait_for_timeout(5000)
            # #             like_kong.click()
            # #             print(f'第{i + 1}条:like为空----开始点击')
            # #             page.wait_for_timeout(1000)
            # #             break
            # #         elif like_dian.is_visible() and like_dian.get_attribute('class') == 'van-icon van-icon-like videoBehaviorFlag':
            # #             page.wait_for_timeout(5000)
            # #             like_dian.click()
            # #             print(f'第{i + 1}likedian有值---开始点击')
            # #             page.wait_for_timeout(1000)
            # #             break
            # #         else:
            # #             print(f'第{i + 1}条没找到喜欢这个class属性 继续吓一跳')
            # #     except Exception as e:
            # #         print('此推荐页喜欢点击异常', e)
            # '''
            page.locator('//*[@class="van-tab__text" and  contains(text(),"热剧")]').click()
            page.locator('(//*[@class="behaviorData__count behaviorData__count--likes"])[1]').wait_for(state='visible')
            page.locator('(//*[@class="videoItem__info"])[1]').wait_for(state='visible')

            hanshu.jgq_all(page,locator='//*[contains(text(),"超级权益卡")]',
                           locator_wait='(//*[@class="c-map"])[1]', quanyi_name='超级权益卡')
            ##消息中心
            hanshu.jgq_all(page,locator='//*[contains(text(),"消息中心")]',
                           locator_wait='(//*[@class="title"])[1]', quanyi_name='消息中心')
            # 点击进入第一个公告
            page.locator('(//*[@class="title"])[1]').click()
            page.wait_for_selector('//*[@class="msg__time"]',state='visible')
            # 返回上一级
            page.go_back()
            page.locator('(//*[@class="title"])[1]').wait_for(state='visible')
            # 搜索
            page.locator('//*[@type="search"]').fill('腾讯')
            page.keyboard.press('Enter')
            print('消息公告搜索')
            page.wait_for_timeout(2000)
            print('test_sy_jgq_2执行结束--')
        except Exception as e:
            print('页面异常:',e)

    # @pytest.mark.skip
    def test_sy_pbl(self,page):
        try:
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='load')

            hanshu.tuijian(page, '.ai-guide__close-icon')

            locator = page.locator('//*[@class="van-tab__text"]').all()
            for i in locator:
                print('瀑布流标题：',i.text_content())
                i.wait_for(state='visible')
                try:
                    page.locator('(//*[@class="vm-container"]//*[@class="van-image__img"])[2]').wait_for(state='visible')
                    locator=page.locator('.card-title__text').nth(1)
                    locator.wait_for(state='visible')
                    print("tab下的商品标题：",locator.text_content())
                except Exception as e:
                    print('标题下的商品未有元素：',e)
                page.wait_for_timeout(500)
                i.click()
            print('test_sy_pbl执行结束')
        except Exception as e:
            print('test_sy_pbl页面异常:',e)


    # 会员
    # @pytest.mark.skip
    def test_huiyuan(self,page):

        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='networkidle')
        page.wait_for_timeout(2000)
        hanshu.tuijian(page,'.ai-guide__close-icon')

        page.locator('(//*[@class="van-tabbar-item__text"])[2]').wait_for(state='visible')
        page.locator('(//*[@class="van-tabbar-item__text"])[2]').click()
        print('进入会员菜单页面')
        page.locator('//*[@class="productItem"]').first.wait_for(state='visible')
        dayin = page.locator('//*[@class="button-text"]')
        dayin.wait_for(state='visible')
        try:
            if dayin.is_visible():
                page.locator('//*[@class="button-text"]').click()
                print('点击立即开通按钮')
                page.locator('//*[@class="codeBtn"]').wait_for(state='visible')
                page.locator('//*[@class="van-checkbox__icon van-checkbox__icon--round"]').click()
                print('点击阅读协议')
                # page.wait_for_timeout(2000)
                # page.locator('//*[@class="codeBtn"]').click()
                # print('获取验证码')
                page.wait_for_timeout(2000)
                page.locator('//*[@class="van-icon van-icon-cross van-popup__close-icon van-popup__close-icon--top-right"]').click()
                page.wait_for_timeout(2000)
                print('关闭弹窗-----')
            else:
                print('没有立即开通按钮，或本月已开通限额次数')
        except Exception as e:
            print('会员 开通可能未找到此元素',e)
        page.wait_for_timeout(2000)
        print('test_huiyuan执行结束--')

    # @pytest.mark.skip
    def test_fenlei(self,page):
        try:
            page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='networkidle')
            page.wait_for_timeout(2000)
            hanshu.tuijian(page,'.ai-guide__close-icon')

            locator = page.locator('(//*[@class="van-tabbar-item__text"])[4]')
            locator.wait_for(state='visible')
            page.wait_for_timeout(1500)
            locator.click()
            print('进入分类页面')
            page.wait_for_load_state('networkidle')
            page.locator('(//*[@class="van-image__img"])[1]').wait_for(state='visible')
            page.locator('(//*[@class="elevator__side"]//*[@class="title"])[1]').wait_for(state='visible')
            print('等待图片和文字加载完成')
            # 下面有封装函数-----------------------
            # locator = page.locator('//*[@class="elevator__side"]//*[@class="title"]')
            # locator_all = locator.all()
            # print('开始循环遍历左侧分类了')
            # for loc in locator_all:
            #     loc.wait_for(state='visible')
            #     loc.click()
            #     print(loc.inner_text())

            print('开始循环遍历左侧分类了')
            hanshu.all_for_click(page,locator='//*[@class="elevator__side"]//*[@class="title"]')

            tab1=page.locator('(//*[@class="elevator__side"]//*[@class="title"])[1]')
            tab1.wait_for(state='visible')
            tab1.click()
            goods = page.locator('.van-image').nth(1)
            goods.wait_for(state='visible')
            goods.click()
            print('进入第一个商品想起详情页')

            page.wait_for_load_state('load')
            dayin = page.locator('(//*[@class="goodsItem__info"])[1]')
            dayin.wait_for(state='visible')
            print('商品详情页商品是：',dayin.inner_text())
            dayin.click()
            page.locator('//*[@class="buttonText"]').wait_for(state='visible')
            page.go_back()
            print('返回上一级')
            page.locator('(//*[@class="van-image__img"])[1]').wait_for(state='visible')
        except Exception as e:
            print('分类页面异常:',e)
        print('test_fenlei执行结束----')

    # @pytest.mark.skip
    def test_wode(self,page):
        page.goto('https://wap.js.10086.cn/hyl/content/super-market/market-index', wait_until='networkidle')
        # 推荐权益
        try:
            hanshu.tuijian(page, '.ai-guide__close-icon')

            page.locator('(//*[@class="van-tabbar-item__text"])[5]').wait_for(state='visible')
            page.locator('(//*[@class="van-tabbar-item__text"])[5]').click()
            print('进入我的页')
            page.wait_for_load_state('load')
            dayin = page.locator('//*[@class="grid__label" and contains(text(),"AI豆")]')
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入AI豆页')
            page.wait_for_load_state('networkidle')
            dayin = page.locator('//*[@class="value"]')
            dayin.wait_for(state='visible')
            print('AI豆的值为：',dayin.inner_text())
            page.locator('(//*[@class="goodsItem__picture"])[1]').wait_for(state='visible')
            # 循环遍历点击-----菜单
            # hanshu.all_for_click(page,locator='(//*[@class="van-tab"])')
            locator=page.locator('(//*[@class="van-tab"])')
            count = min(locator.count(),10)
            for i in range(count):
                locator.nth(i).wait_for(state='visible')
                locator.nth(i).click()
                print('点击菜单：',locator.nth(i).inner_text())

            page.go_back()
            print('返回上一级')
            page.wait_for_load_state('load')
            dayin = page.locator('//*[@class="grid__label" and contains(text(),"爱购券")]')
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入爱购券页面')

            page.wait_for_load_state('networkidle')

            dayin = page.locator('//*[@class="option-group__item__info__title radioBox__info__title" and text()=" 兑换券 "]')
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入兑换券')
            page.go_back()
            print('返回上一级')
            page.wait_for_load_state('networkidle')
            dayin = page.locator('//*[@class="grid__label" and contains(text(),"红包")]')
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入红包页')
            dayin = page.locator('(//*[@class="jyRedPacketList__amount"])[1]')
            dayin.wait_for(state='visible')
            print('最近的红包发放额度：',dayin.inner_text())
            page.go_back()
            page.wait_for_load_state('networkidle')
        except Exception as e:
            print('页面出现报错',e)

        try:
            # 遍历 全部订单 至 优+权益
            locator1 = page.locator('//*[@class="gridMenu__text"]')
            locator1.first.wait_for(state='visible')
            locator_all = locator1.all()
            for loc in locator_all:
                if loc.inner_text() == '微信卡包':
                    continue
                else:
                    loc.wait_for(state='visible')
                    print(loc.inner_text())
                    loc.click()
                    page.wait_for_load_state('networkidle')
                    page.go_back()
                    page.wait_for_load_state('networkidle')
                    locator1.first.wait_for(state='visible')
        except Exception as e:
            print('页面出现报错',e)

        page.mouse.move(50,500)
        page.wait_for_timeout(1000)
        print('test_wode执行结束--')

    # 周边好生活 首页
    # @pytest.mark.skip
    def test_rwy_sy(self,page):
        page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-index', wait_until='load')
        # 周边好生活
        # hanshu.jgq_all(page,locator='(//*[contains(text(),"周边好生活")])[1]',
        #                locator_wait='(//*[@class="gridItem__icon van-icon"])[1]', quanyi_name='周边好生活')
        try:
            page.locator('(//*[@class="goodsItem goodsItem--vertical"])[1]//*[@class="van-image"]').wait_for(state='visible')

            dayin = page.locator('//div/div/i[@role="button"]')
            try:
                if dayin.count() > 0:
                    page.locator('//div/div/i[@role="button"]').click()
                else:
                    print('周边商城进入 没广告')
            except Exception as e:
                print('周边商城广告位置报错了',e)
            # 点击权益福袋
            page.click('//*[@class="gridItem__text" and contains(text(),"权益福袋")]')
            page.wait_for_timeout(2000)
            dayin_1 = page.locator('(//*[@class="goodsList"]//*[@class="van-image__img"])[1]')
            dayin_1.wait_for(state='visible')
            # 点击第一个商品 进入详情页
            dayin_1.click()
            print('进入商品详情页')
            page.locator('.goods-base-info__name').first.wait_for(state='visible')

            page.mouse.wheel(50,600)
            page.wait_for_timeout(2000)
            page.go_back()
            print('返回上一级')
            page.locator('(//*[@class="goodsList"])[1]//*[@class="title"]').wait_for(state='visible')

            page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-index',wait_until='load')
            page.locator('(//*[@class="goodsItem goodsItem--vertical"])[1]//*[@class="van-image"]').wait_for(
                state='visible')
            # 点击首页的兑换券
            page.locator('//*[@class="coupon"]').wait_for(state='visible')
            page.locator('//*[@class="coupon"]').click()
            print('进入兑换券')
            page.wait_for_load_state('load')

            page.locator('(//*[@class="name"])[1]').click()
            print('进入AI豆页')
            page.locator('//*[@class="ai-bean-count__use" and contains(text(),"查看明细")]').wait_for(state='visible')

            page.locator('(//*[@class="name"])[3]').click()
            print('进入红包')
            page.locator('(//*[@class="jyRedPacketList__title"])[1]').wait_for(state='visible')

            page.locator('//*[contains(text(),"使用记录")]').click()
            print('进入使用记录页')
            page.wait_for_selector('(//*[@class="van-list"])[2]//*[@class="jyRedPacketList__item"][4]')

            page.locator('(//*[@class="name"])[4]').click()
            print('进入福金页')
            page.locator('//*[contains(text(),"已使用")]').click()

            dayin = page.locator('(//*[@class="itemTop__value"])[1]')
            dayin.is_visible()
            print('已使用的福金额度',dayin.inner_text())

            #下滑
            page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-index',wait_until='networkidle')
            print('返回任我用首页')

            locator = page.locator('//*[@class="more"]')
            locator.first.wait_for(state='visible')

            count = min(locator.count(), 3)
            for i in range(count):
                locator.nth(i).click()
                page.wait_for_timeout(2000)
                page.go_back()
                locator.nth(i).wait_for(state='visible')

            page.locator('(//*[@class="modular modular--default"])[2]').wait_for(state='visible')
            page.mouse.wheel(50,600)
            page.wait_for_timeout(2000)
            page.locator('((//*[@class="modular modular--default"])[2]//*[@class="goodsItem goodsItem--vertical"])[1]').click()
            print('进入商品详情页')

            gm = page.locator('//*[@class="g-button g-button-type--primary g-button-size--normal"]')
            gm.wait_for(state='visible')
            gm.click()
            print('点击购买弹窗')
            page.wait_for_timeout(2000)

            page.locator('//*[@class="van-icon van-icon-cross van-popup__close-icon van-popup__close-icon--top-right"]').click()
            print('关闭购买弹窗')
        except Exception as e:
            print('页面出现报错',e)
        print('test_rwy_sy执行结束--')

    # 权益广场 我的撒大苏打实打实的11112233344
    @pytest.mark.skip
    def test_rwy_qigc(self,page):
        page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-index', wait_until='load')
        try:
            dayin = page.locator('//*[contains(text(),"权益广场")]')
            dayin.is_visible()
            dayin.click()
            print('进入权益广场')
            page.wait_for_load_state('networkidle')
            page.locator('(//*[@class="cateBox__side"]//*[@class="van-sidebar-item__text"])[1]').wait_for(state='visible')
            # 这个不用了 下面有循环
            # page.locator('(//*[@class="van-image"])[1]').wait_for(state='visible')
            # page.locator('(//*[@class="cateBox__side"]//*[@class="van-sidebar-item__text"])[2]').click()
            # print('点击第二个标签')
            # page.locator('(//*[@class="van-image"])[1]').wait_for(state='visible')

            # 循环遍历点击 封装----------------------------
            hanshu.all_for_click(page, locator='//*[@class="cateBox__side"]//*[@class="van-sidebar-item__text"]')

            page.locator('(//*[@class="cateBox__side"]//*[@class="van-sidebar-item__text"])[1]').click()
            page.locator('(//*[@class="van-image"])[1]').click()
            print('进入商品详情页')
            dayin = page.locator('//*[@class="goods-base-info__name"]')
            dayin.is_visible()
            print(dayin.inner_text())

            page.go_back()
            print('返回上一级')

            # 我的页--------------
            page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-index', wait_until='networkidle')
            dayin = page.locator('(//*[@class="van-tabbar-item__text"]/span)[4]')
            dayin.is_visible()
            dayin.click()
            print('进入我的页')
            page.locator('//*[@class="gridMenu__text" and text()=" 全部 "]').wait_for(state='visible')
            page.locator('(//*[@class="waterfallList"]//*[@class="van-image"])[1]').wait_for(state='visible')
            page.locator('//*[@class="gridMenu__text" and text()=" 全部 "]').click()
            print('进入全部订单')
            dayin = page.locator('//*[@class="g-button__text"]').first
            dayin.wait_for(state='visible')
            dayin.click()
            print('进入查看详情页')
            page.wait_for_timeout(2000)
            page.go_back()
            print('返回上一级')
            dayin.wait_for(state='visible')
            page.wait_for_timeout(1000)
            page.go_back()
            print('返回上一级')
            page.wait_for_timeout(2000)

            page.goto('https://wap.js.10086.cn/hyl/content/easy-use/easy-use-mine', wait_until='networkidle')
            print('我的订单')
            locator = page.locator('//*[@class="gridMenu__text"]')
            locator.first.wait_for(state='visible')
            for i in locator.all():
                i.click()
                page.wait_for_timeout(2000)
                page.go_back()
                i.wait_for(state='visible')

            print('执行结束-----------------------')
        except Exception as e:
            print('页面出现报错',e)
        print('test_rwy_qigc执行结束--')