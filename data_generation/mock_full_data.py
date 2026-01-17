"""
数据生成模块 - Mock数据生成器

【数据流分类说明】
本模块生成两类数据流，模拟真实电商业务环境：

1. 业务数据流（Business Data）：
   - 模拟业务系统每天定时Dump的快照文件
   - 包含：用户信息（user_info）、商品信息（sku_info）、订单信息（order_info）、订单详情（order_detail）
   - 特点：全量/增量更新，数据相对结构化

2. 行为日志流（Behavior Data）：
   - 模拟App端埋点上报的日志文件
   - 包含：用户行为日志（app_log）
   - 特点：实时流式数据，JSON格式，非结构化

【数据质量设计】
为了确保DWD清洗层有实质性的工作（数据清洗是毕设的重要得分点），
本模块会生成5-10%的脏数据，包括：
- 空值（NULL）
- 异常金额（负数、超大值）
- 格式错误（日期格式、类型不匹配）
- 数据不一致（订单状态与金额不匹配等）
"""

import csv
import json
import random
import os
import time
from datetime import datetime, timedelta
from faker import Faker
import sys

# ================= 配置区 =================
# 生成数据的日期
if len(sys.argv) > 1:
    TARGET_DATE = sys.argv[1]
else:
    TARGET_DATE = "2025-11-11"
# 数据量配置
USER_COUNT = 100        # 生成多少个用户
SKU_COUNT = 50          # 生成多少个商品
ORDER_COUNT = 200       # 生成多少个订单
LOG_SESSION_COUNT = 300 # 生成多少个日志会话

# 数据质量配置
DIRTY_DATA_RATIO = 0.08  # 脏数据比例 8%（5-10%范围内）

# 输出目录
OUTPUT_DIR = "/opt/module/applog/mock_cache"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

fake = Faker("zh_CN")

# 商品类别（与 generate_frontend_data.py 保持一致）
CATEGORIES = [
    "数码3C", "服装", "家居", "美妆", "食品", "运动", "图书", "母婴",
    "家电", "汽车用品", "玩具", "宠物用品", "办公用品", "户外用品"
]

# 商品名称模板（与 generate_frontend_data.py 保持一致）
PRODUCT_TEMPLATES = {
    "数码3C": ["iPhone", "华为", "小米", "OPPO", "vivo", "MacBook", "iPad", "AirPods", "Apple Watch", "Sony", "Samsung", "联想", "戴尔", "华硕"],
    "服装": ["T恤", "牛仔裤", "连衣裙", "外套", "运动鞋", "休闲鞋", "衬衫", "卫衣", "风衣", "羽绒服", "毛衣", "短裤"],
    "家居": ["沙发", "床", "桌子", "椅子", "灯具", "窗帘", "地毯", "装饰画", "茶几", "衣柜", "床头柜", "鞋柜"],
    "美妆": ["口红", "粉底", "眼影", "面膜", "精华", "面霜", "香水", "卸妆水", "防晒霜", "隔离霜", "眉笔", "腮红"],
    "食品": ["零食", "饮料", "水果", "坚果", "茶叶", "咖啡", "巧克力", "饼干", "薯片", "泡面", "酸奶", "牛奶"],
    "运动": ["跑步鞋", "篮球鞋", "瑜伽垫", "哑铃", "跑步机", "运动服", "护膝", "健身球", "跳绳", "羽毛球拍", "乒乓球拍", "网球拍"],
    "图书": ["小说", "教材", "绘本", "工具书", "杂志", "漫画", "文学", "历史", "科学", "哲学", "心理学", "经济学"],
    "母婴": ["奶粉", "尿不湿", "婴儿车", "安全座椅", "儿童玩具", "婴儿床", "学步车", "儿童绘本", "婴儿服", "奶瓶", "安抚奶嘴", "湿巾"],
    "家电": ["电视", "冰箱", "洗衣机", "空调", "微波炉", "电饭煲", "热水器", "吸尘器", "空气净化器", "加湿器", "烤箱", "榨汁机"],
    "汽车用品": ["行车记录仪", "车载充电器", "汽车脚垫", "方向盘套", "汽车香水", "车载支架", "轮胎", "机油", "雨刷", "汽车贴膜", "导航仪", "倒车雷达"],
    "玩具": ["积木", "拼图", "遥控车", "芭比娃娃", "变形金刚", "乐高", "益智玩具", "电动玩具", "毛绒玩具", "模型", "棋类", "桌游"],
    "宠物用品": ["狗粮", "猫粮", "宠物玩具", "猫砂", "宠物窝", "牵引绳", "宠物碗", "宠物衣服", "猫抓板", "狗链", "宠物洗护", "宠物零食"],
    "办公用品": ["笔记本", "笔", "文件夹", "订书机", "打印机", "复印纸", "便利贴", "计算器", "文件柜", "办公椅", "鼠标垫", "U盘"],
    "户外用品": ["帐篷", "睡袋", "登山包", "户外鞋", "登山杖", "户外手电", "户外炊具", "防潮垫", "户外服装", "指南针", "户外水壶", "户外椅"]
}

# 各类别价格范围配置（与 generate_frontend_data.py 保持一致）
PRICE_RANGES = {
    "数码3C": (500, 15000),
    "服装": (50, 300),
    "家居": (200, 5000),
    "美妆": (30, 600),
    "食品": (10, 200),
    "运动": (80, 2000),
    "图书": (20, 200),
    "母婴": (50, 1500),
    "家电": (300, 8000),
    "汽车用品": (50, 3000),
    "玩具": (30, 800),
    "宠物用品": (20, 500),
    "办公用品": (10, 1000),
    "户外用品": (100, 2000)
}

# 商品名称后缀（按类别选择，与 generate_frontend_data.py 保持一致）
NAME_SUFFIXES = {
    "数码3C": ["Pro", "Max", "Plus", "Ultra", "", "SE", "Air", "Mini"],
    "服装": ["2025", "新款", "经典", "时尚", "", "春季", "夏季", "秋冬"],
    "家居": ["豪华", "简约", "现代", "北欧", "", "原木", "环保", "智能"],
    "美妆": ["丝绒", "哑光", "珠光", "持久", "", "限量", "经典", "新款"],
    "食品": ["原味", "香辣", "甜味", "酸味", "", "特惠装", "家庭装", "尝鲜装"],
    "运动": ["专业", "入门", "进阶", "专业级", "", "透气", "防滑", "减震"],
    "图书": ["精装", "平装", "电子版", "典藏版", "", "新版", "修订版", "限量版"],
    "母婴": ["安全", "健康", "舒适", "天然", "", "新生儿", "婴幼儿", "儿童"],
    "家电": ["智能", "节能", "大容量", "超静音", "", "变频", "一级能效", "旗舰"],
    "汽车用品": ["通用", "专车专用", "免安装", "原装", "", "升级版", "防滑", "高清"],
    "玩具": ["益智", "电动", "遥控", "拼装", "", "安全", "经典", "新款"],
    "宠物用品": ["天然", "营养", "舒适", "安全", "", "幼犬", "成犬", "全猫粮"],
    "办公用品": ["商务", "学生", "办公", "专业", "", "大容量", "便携", "耐用"],
    "户外用品": ["专业", "轻量", "防水", "防风", "", "露营", "徒步", "登山"]
}

# 类别到category3_id的映射（用于ODS层表结构）
CATEGORY_TO_ID = {
    "数码3C": "101",
    "服装": "102",
    "家居": "103",
    "美妆": "104",
    "食品": "105",
    "运动": "106",
    "图书": "107",
    "母婴": "108",
    "家电": "109",
    "汽车用品": "110",
    "玩具": "111",
    "宠物用品": "112",
    "办公用品": "113",
    "户外用品": "114"
}

# ================= 1. 生成商品 (SKU) =================
def generate_sku():
    """
    生成商品数据（业务数据流）
    使用与 generate_frontend_data.py 相同的商品生成逻辑，但输出category3_id用于ODS层
    
    数据质量问题：
    - 8%的脏数据比例（空值、异常价格、格式错误）
    - 确保DWD清洗层有实质性的数据清洗工作
    """
    print("正在生成商品数据 (sku_info) [业务数据流]...")
    dirty_count = 0
    sku_list = []
    
    for i in range(SKU_COUNT):
        is_dirty = random.random() < DIRTY_DATA_RATIO
        if is_dirty:
            dirty_count += 1
        
        # 使用与 generate_frontend_data.py 相同的商品生成逻辑
        category = random.choice(CATEGORIES)
        templates = PRODUCT_TEMPLATES.get(category, ["商品"])
        brand = random.choice(templates)
        
        # 生成商品名称（与 generate_frontend_data.py 保持一致）
        suffix = random.choice(NAME_SUFFIXES.get(category, [""]))
        if suffix:
            if category in ["数码3C", "家电", "汽车用品"]:
                name = f"{brand}{suffix} {random.randint(10, 20)}"
            elif category in ["服装", "食品", "图书", "美妆"]:
                name = f"{brand} {suffix}"
            else:
                name = f"{brand}{suffix}" if random.random() > 0.5 else f"{brand} {suffix}"
        else:
            name = brand if random.random() > 0.7 else f"{brand} {random.randint(1, 20)}"
        
        # 根据类别设置价格范围（与 generate_frontend_data.py 保持一致）
        price_min, price_max = PRICE_RANGES.get(category, (20, 500))
        price = random.randint(price_min, price_max)
        
        # 脏数据：异常价格
        if is_dirty and random.random() < 0.3:  # 30%概率生成异常价格
            price = random.choice([-abs(price), price * 1000, 0])  # 负数、超大值、零值
        
        # 脏数据：空名称
        if is_dirty and random.random() < 0.2:  # 20%概率生成空名称
            name = ''
        
        # 脏数据：格式错误的日期
        if is_dirty and random.random() < 0.2:  # 20%概率格式错误
            create_time = "2025-13-32 25:70:99"
        else:
            create_time = "2025-01-01 00:00:00"
        
        # 获取category3_id（用于ODS层表结构）
        category3_id = CATEGORY_TO_ID.get(category, "114")  # 默认户外用品
        
        sku_list.append({
            "id": i + 1,
            "spu_id": random.randint(1000, 9999),
            "price": price,
            "sku_name": name,
            "category3_id": category3_id,
            "create_time": create_time
        })

    # 写入 CSV
    # 格式：id, spu_id, price, sku_name, category3_id, create_time (匹配ODS表结构)
    with open(f"{OUTPUT_DIR}/sku_info.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        for sku in sku_list:
            writer.writerow([
                str(sku["id"]), 
                str(sku["spu_id"]),
                sku["price"], 
                sku["sku_name"], 
                sku["category3_id"],  # 使用category3_id而不是category名称
                sku["create_time"]
            ])
    
    print(f"  商品数据生成完成：正常 {SKU_COUNT - dirty_count} 条，脏数据 {dirty_count} 条 ({dirty_count/SKU_COUNT*100:.1f}%)")
    return sku_list, dirty_count

# ================= 2. 生成用户 (User) - 业务数据流 =================
def generate_user():
    """
    生成用户数据（业务数据流）
    
    数据质量问题：
    - 8%的脏数据比例（空值、异常年龄、格式错误）
    - 确保DWD清洗层有实质性的数据清洗工作
    """
    print("正在生成用户数据 (user_info) [业务数据流]...")
    user_list = []
    dirty_count = 0
    
    for i in range(1, USER_COUNT + 1):
        is_dirty = random.random() < DIRTY_DATA_RATIO
        
        if is_dirty:
            dirty_count += 1
            # 生成脏数据：空值、异常年龄、格式错误
            dirty_type = random.choice(['null_email', 'null_phone', 'invalid_age', 'invalid_gender', 'invalid_date'])
            
            if dirty_type == 'null_email':
                email = ''  # 空值
            elif dirty_type == 'null_phone':
                phone_num = ''  # 空值
            else:
                email = fake.email()
                phone_num = fake.phone_number()
            
            if dirty_type == 'invalid_age':
                age = random.choice([-1, 0, 150, 200])  # 异常年龄
            else:
                age = random.randint(18, 50)
            
            if dirty_type == 'invalid_gender':
                gender = random.choice(['X', 'UNKNOWN', ''])  # 无效性别
            else:
                gender = random.choice(["M", "F"])
            
            if dirty_type == 'invalid_date':
                create_time = "2025-13-32 25:70:99"  # 格式错误
            else:
                create_time = fake.date_time_between(start_date="-1y", end_date=datetime.strptime(TARGET_DATE, "%Y-%m-%d")).strftime("%Y-%m-%d %H:%M:%S")
        else:
            # 正常数据
            gender = random.choice(["M", "F"])
            email = fake.email()
            phone_num = fake.phone_number()
            age = random.randint(18, 50)
            create_time = fake.date_time_between(start_date="-1y", end_date=datetime.strptime(TARGET_DATE, "%Y-%m-%d")).strftime("%Y-%m-%d %H:%M:%S")
        
        user_list.append({
            "id": i,
            "login_name": fake.user_name(),
            "nick_name": fake.name(),
            "name": fake.name(),
            "phone_num": phone_num if 'phone_num' in locals() else fake.phone_number(),
            "email": email if 'email' in locals() else fake.email(),
            "gender": gender,
            "age": age,
            "create_time": create_time
        })

    with open(f"{OUTPUT_DIR}/user_info.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        for u in user_list:
            writer.writerow([u["id"], u["login_name"], u["nick_name"], u["name"], u["phone_num"], u["email"], u["gender"], u["age"], u["create_time"]])
    
    print(f"  用户数据生成完成：正常 {USER_COUNT - dirty_count} 条，脏数据 {dirty_count} 条 ({dirty_count/USER_COUNT*100:.1f}%)")
    return user_list, dirty_count

# ================= 3. 生成订单 & 详情 (Order & Detail) - 业务数据流 =================
def generate_orders(users, skus):
    """
    生成订单数据（业务数据流）
    
    数据质量问题：
    - 8%的脏数据比例（异常金额、数据不一致、格式错误）
    - 确保DWD清洗层有实质性的数据清洗工作
    """
    print("正在生成订单和详情数据 (order_info & order_detail) [业务数据流]...")
    order_list = []
    detail_list = []
    detail_id_counter = 1
    dirty_count = 0
    
    for i in range(1, ORDER_COUNT + 1):
        user = random.choice(users)
        create_time = f"{TARGET_DATE} {random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}"
        is_dirty = random.random() < DIRTY_DATA_RATIO
        if is_dirty:
            dirty_count += 1
        
        # 随机决定这个订单买几种商品 (1-3种)
        item_count = random.randint(1, 3)
        selected_skus = random.sample(skus, item_count)
        
        total_amount = 0
        
        # 生成订单详情
        for sku in selected_skus:
            sku_num = random.randint(1, 2)
            order_price = sku["price"]
            
            if is_dirty and random.random() < 0.3:  # 30%概率生成异常金额
                order_price = random.choice([-abs(order_price), order_price * 1000, 0])  # 负数、超大值、零值
            
            total_amount += order_price * sku_num
            
            detail_list.append([
                detail_id_counter, # detail_id
                i,                 # order_id
                sku["id"],         # sku_id
                sku["sku_name"],   # sku_name
                order_price,       # order_price
                sku_num,           # sku_num
                create_time        # create_time
            ])
            detail_id_counter += 1
        
        # 生成订单主表
        # 状态: 1001:未支付, 1002:已支付
        status = random.choice(['1001', '1002', '1002', '1002', '1004'])
        
        if is_dirty:
            dirty_type = random.choice(['negative_amount', 'inconsistent_status', 'invalid_date', 'null_user'])
            if dirty_type == 'negative_amount':
                total_amount = -abs(total_amount)  # 负数金额
            elif dirty_type == 'inconsistent_status':
                status = '1002' if total_amount < 0 else '1001'  # 数据不一致：负数金额但已支付
            elif dirty_type == 'invalid_date':
                create_time = "2025-13-32 25:70:99"  # 格式错误
            elif dirty_type == 'null_user':
                user_id = -1  # 无效用户ID
            else:
                user_id = user["id"]
        else:
            user_id = user["id"]
        
        order_list.append([
            i,                  # id
            f"订单_{fake.uuid4()[:8]}", # consignee (这里简化用字符串代替)
            total_amount,       # total_amount
            status,             # order_status
            user_id if 'user_id' in locals() else user["id"],  # user_id
            create_time         # create_time
        ])

    with open(f"{OUTPUT_DIR}/order_info.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(order_list)
        
    with open(f"{OUTPUT_DIR}/order_detail.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(detail_list)
    
    print(f"  订单数据生成完成：正常 {ORDER_COUNT - dirty_count} 条，脏数据 {dirty_count} 条 ({dirty_count/ORDER_COUNT*100:.1f}%)")
    return dirty_count

# ================= 4. 生成日志 (JSON Log) - 行为日志流 =================
def generate_logs(users, skus):
    """
    生成行为日志数据（行为日志流）
    
    说明：
    - 模拟App端埋点上报的日志文件
    - JSON格式，非结构化数据
    - 实时流式数据特征
    """
    print("正在生成日志数据 (app_log) [行为日志流]...")
    pages = ["home", "good_list", "good_detail", "cart", "trade", "payment"]
    
    filename = f"{OUTPUT_DIR}/app-{TARGET_DATE}.log"
    with open(filename, 'w', encoding='utf-8') as f:
        for _ in range(LOG_SESSION_COUNT):
            uid = random.choice(users)["id"]
            
            # 随机生成时间戳
            base_ts = int(time.mktime(time.strptime(TARGET_DATE, "%Y-%m-%d"))) * 1000
            ts = base_ts + random.randint(0, 86400000)
            
            # 公共字段
            common = {
                "ar": "CN", "uid": str(uid), "os": "Android", "ch": "Appstore"
            }
            
            # 随机生成 3-8 个动作
            for _ in range(random.randint(3, 8)):
                page_id = random.choice(pages)
                ts += random.randint(1000, 60000)
                
                log_entry = {
                    "common": common,
                    "page": {
                        "page_id": page_id,
                        "item": str(random.choice(skus)["id"]) if page_id == "good_detail" else None,
                        "during_time": random.randint(3000, 20000)
                    },
                    "ts": ts
                }
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

# ================= 主程序 =================
if __name__ == "__main__":
    print(f"=== 开始生成 {TARGET_DATE} 的全套数据 ===")
    print("\n【数据流分类】")
    print("- 业务数据流：user_info, sku_info, order_info, order_detail")
    print("- 行为日志流：app_log")
    print(f"\n【数据质量配置】脏数据比例：{DIRTY_DATA_RATIO*100:.0f}%\n")
    
    # 1. 先生成基础维度（业务数据流）
    skus, sku_dirty_count = generate_sku()
    users, user_dirty_count = generate_user()
    
    # 2. 基于维度生成事实（业务数据流）
    order_dirty_count = generate_orders(users, skus)
    
    # 3. 生成行为日志（行为日志流）
    generate_logs(users, skus)
    
    # 数据质量统计
    total_records = SKU_COUNT + USER_COUNT + ORDER_COUNT
    total_dirty = sku_dirty_count + user_dirty_count + order_dirty_count
    dirty_ratio = (total_dirty / total_records * 100) if total_records > 0 else 0
    
    print(f"\n【数据质量统计】")
    print(f"  总记录数：{total_records}")
    print(f"  脏数据数：{total_dirty}")
    print(f"  脏数据比例：{dirty_ratio:.2f}%")
    
    print(f"\n✅ 数据生成完毕！请查看 {OUTPUT_DIR} 目录。")
    print("生成文件列表:")
    print("1. sku_info.csv (商品表)")
    print("2. user_info.csv (用户表)")
    print("3. order_info.csv (订单主表)")
    print("4. order_detail.csv (订单详情表)")
    print(f"5. app-{TARGET_DATE}.log (日志文件)")