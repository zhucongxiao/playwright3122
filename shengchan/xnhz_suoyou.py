import pandas as pd
from openpyxl.reader.excel import load_workbook
from openpyxl.styles import Alignment

# 需要安装 pandas
# 一定要记住，汇总表格时，不要打开原数据文档，--------------
# 读入 Excel 读取取原始数据
# df = pd.read_excel(r'D:\Python3122\playwrightchongshi\pythonProject\report\excle_bianxie.xlsx')
# df = pd.read_excel(r'D:\Python3122\playwrightchongshi\pythonProject\report\excle_fengz.xlsx')
# df = pd.read_excel(r'C:\Users\zcx\Desktop\ceshipy.xlsx')
df = pd.read_excel(r'C:\Users\zcx\Desktop\ribaoshuju.xlsx')

# 在原数据表格中新增辅助列（<=3秒次数、>=5秒次数、成功次数）-------------------
# 如果耗时 ≤3，则记 1否则记 0（方便后面统计次数）
# df 是你的 Excelribaoshuju数据表  df["<=3s次数"] 指的是 新增一列名为 “<=3s次数” 的列
# '耗时' 是你原始表中的列表，要对应
df['<=3s次数'] = df['耗时'].apply(lambda x: 1 if x < 3 else 0)
df['>=5s次数'] = df['耗时'].apply(lambda x: 1 if x >= 5 else 0)
# 加载结果是 "成功" → 1，否则 0用于后面求成功率
df['结果'] = df['加载结果'].apply(lambda x: 1 if x == '成功' else 0)

zhibiao_qufen = ['PCP接口', '活动接口', '商户接口','公告接口']
df['单位'] = df['页面名称'].apply(lambda x: '成功' if x in zhibiao_qufen else 's')

'''
# 如原始数据中有指标名称，那就不用重新创建副列了，直接在聚合中用 这个字段就行了
# # 使用 apply 逐行判断页面名称，而不是判断整个 Series
# df['指标名称1'] = df['页面名称'].apply(
#     lambda x: '平台可用性' if x in zhibiao_qufen else '页面加载时延'
# )
'''
# 按页面名称groupby分组并汇总
# 把相同 “页面名称” 的记录放在一起，做统计。.agg() 就生成了与第二张表几乎一模一样的内容。
result = df.groupby('页面名称').agg(
    # count 页面名称 = 这一页出现了几次
    拨测次数=('页面名称','count'),
    # ≥5 秒标记列求和 = 大于等于 5 秒的总次数
    大于等于5秒次数=('>=5s次数','sum'),
    小于等于3秒次数=('<=3s次数','sum'),
    # “耗时” 做平均、最大、最小值统计。
    平均耗时=('耗时','mean'),
    最大值=('耗时','max'),
    最小值=('耗时','min'),
    # 成功列只有 1 或 0 所以取平均 = 成功次数 / 总次数
    加载成功率=('结果','mean'),
    指标名称=('指标名称','first'),
    单位=('单位','first')
)
# 重置索引，让"页面名称"变回普通列
result = result.reset_index()

# 计算新增衍生字段-----------------------
# 新增 <=3秒占比
# 小于等于 3 秒次数 ÷ 总次数  这正是第二张表中的 <=3秒占比
result['<=3秒占比']=result['小于等于3秒次数']/result['拨测次数']
# print(result.columns)
# 转化为百分比
result['加载成功率']=(result['加载成功率']*100).round(2).astype(str) + '%'
# result['页面加载成功率'] = '100.00%'
# 转为百分比显示（乘以100并保留两位小数）
result['<=3秒占比'] = (result['<=3秒占比']*100).round(2).astype(str) + '%'

result['平均值'] = result['平均耗时'].round(3)
# result['单位'] = 's'
result['页面加载异常次数'] = '0'

# 商户------------------------------------------------------------------------------------
# 处理任我选商户和周边好生活商户，除拨测次数外其他字段设置为可手动修改
# 先将所有相关列转换为字符串类型，以便可以设置空白值
result['大于等于5秒次数'] = result['大于等于5秒次数'].astype(str)
result['页面加载异常次数'] = result['页面加载异常次数'].astype(str)
result['小于等于3秒次数'] = result['小于等于3秒次数'].astype(str)
result['<=3秒占比'] = result['<=3秒占比'].astype(str)
result['加载成功率'] = result['加载成功率'].astype(str)
result['平均值'] = result['平均值'].astype(str)
result['最大值'] = result['最大值'].astype(str)
result['最小值'] = result['最小值'].astype(str)
result['单位'] = result['单位'].astype(str)

# 处理任我选商户和周边好生活商户，除拨测次数外其他字段设置为空白
for index, row in result.iterrows():
    if row['页面名称'] in ['任我选商户', '周边好生活商户']:
        # 保留拨测次数，其他字段设置为空白
        result.at[index, '大于等于5秒次数'] = '/'
        result.at[index, '页面加载异常次数'] = '/'
        result.at[index, '小于等于3秒次数'] = '/'
        result.at[index, '<=3秒占比'] = '/'
        result.at[index, '加载成功率'] = '100.0%'
        result.at[index, '平均值'] = '/'
        result.at[index, '最大值'] = '/'
        result.at[index, '最小值'] = '/'
        result.at[index, '单位'] = '成功'

# AI豆值-------------------------业务可用性--------------------------------------------------------
# ====== 手动添加业务可用性数据（写死在代码中）======
# 这些页面不在原始数据中，直接硬编码添加
yewu_pages = ['AI豆值','爱购券值','红包值']
'''
定义页面列表：['AI 豆', '爱购券', '红包']
循环添加：每个页面创建一行新数据
检查重复：如果原始数据中已有这些页面，就不重复添加
设置固定值：
指标名称 = "业务可用性"
拨测次数 = 1
加载成功率 = "100.00%"
单位 = "一致"
其他统计值 = "/"（因为接口类页面不适用耗时统计）
'''
# 调试：打印当前 result 中已有的页面名称
# print("当前 result 中的页面名称:")
# print(result['页面名称'].tolist())
# print("\n")
for page in yewu_pages:
    # 检查是否已存在，避免重复添加
    if page not in result['页面名称'].values:
        new_row = pd.DataFrame([{
            '指标名称': '业务可用性',
            '页面名称': page,
            '拨测次数': 1,
            '大于等于5秒次数': '/',
            '页面加载异常次数': '/',
            '小于等于3秒次数': '/',
            '<=3秒占比': '/',
            '加载成功率': '100.0%',
            '平均值': '/',
            '最大值': '/',
            '最小值': '/',
            '单位': '一致'
        }])
        result = pd.concat([result, new_row], ignore_index=True)

# 调整字段顺序------------------------------
result = result[['指标名称','页面名称','拨测次数','大于等于5秒次数','页面加载异常次数',
                               '小于等于3秒次数','<=3秒占比','加载成功率',
                               '平均值','最大值','最小值','单位']]


# ====== 自定义页面排序：指定页面沉底 ======
# 定义排序优先级：普通页面(0) < 一般接口(1) < 商户相关(2)
def get_sort_weight(page_name):
    # 商户相关页面，优先级最高
    if page_name in ['任我选商户', '周边好生活商户']:
        return 2
    # 一般接口页面，优先级次之
    elif page_name in ['PCP接口', '活动接口', '商户接口', '公告接口']:
        return 1
    # 普通页面，优先级最低
    elif page_name in ['AI豆值', '爱购券值', '红包值']:
        return 3
    else:
        return 0

# 新增排序辅助列
result['排序权重'] = result['页面名称'].apply(get_sort_weight)
# 打印排序权重
# print("\n页面名称对应的排序权重:")
# print(result[['页面名称', '排序权重']].to_dict('records'))

# 先按权重排序，权重相同再按页面名称排序
result = result.sort_values(by=['排序权重', '页面名称'])
# 删除辅助列
result = result.drop(columns=['排序权重'])


'''
# 新增排序辅助列 - 二级权重
# 第一级：是否为沉底页面（0=普通页面，1=沉底页面）
result['排序权重 1'] = result['页面名称'].apply(
    lambda x: 1 if x in bottom_pages else 0
)
# 第二级：沉底页面中，业务可用性排最后（0=平台可用性，1=业务可用性）
result['排序权重 2'] = result.apply(
    lambda row: 1 if (row['排序权重 1'] == 1 and row['指标名称'] == '业务可用性') else 0,
    axis=1
)
# 第三级：按页面名称排序
result = result.sort_values(by=['排序权重 1', '排序权重 2', '页面名称'])
# 删除辅助列
result = result.drop(columns=['排序权重 1', '排序权重 2'])
'''

# 调整字段顺序和 新增字段衍生字有关系
# 生成你的第二张表。输出文件
# excle_filename = r"D:\Python3122\playwrightchongshi\pythonProject\report\huizong_result.xlsx"
excle_filename = r"C:\Users\zcx\Desktop\ribaohuizong.xlsx"
# 先写入 excel
result.to_excel(excle_filename, index=False)

# 再用 openpyxl 打开，设置样式
wb = load_workbook(excle_filename)
ws = wb.active

# 设置所有单元格居中
for row in ws.iter_rows():
    for cell in row:
        cell.alignment = Alignment(horizontal='center', vertical='center')

wb.save(excle_filename)
wb.close()
print("输出完成 → ribaohuizong.xlsx")
