import os
import random
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

# 测试数据：10个不同的员工信息
test_employees = [
    {
        "name": "张三",
        "id_card": "110101199001011234",
        "file_type": "入职材料",
        "content": "员工入职登记表\n\n姓名：张三\n性别：男\n出生日期：1990年1月1日\n身份证号：110101199001011234\n\n入职部门：技术部\n职位：软件工程师\n入职日期：2024年1月1日\n\n申请人签字：张三\n日期：2024年1月1日"
    },
    {
        "name": "李四",
        "id_card": "310101198505154321",
        "file_type": "体检报告",
        "content": "健康体检报告\n\n姓名：李四\n性别：女\n年龄：39岁\n身份证号：310101198505154321\n\n体检单位：XX医院体检中心\n体检日期：2024年3月15日\n\n体检结论：\n1. 一般检查：正常\n2. 血常规：正常\n3. 肝功能：正常\n4. 心电图：正常\n\n医生建议：定期复查，保持健康生活方式。\n\n医生签字：王医生\n日期：2024年3月16日"
    },
    {
        "name": "王五",
        "id_card": "440101199208205678",
        "file_type": "证书",
        "content": "毕业证书\n\n证书编号：202406300001\n\n学生王五，性别男，1992年8月20日生，身份证号：440101199208205678。\n\n于2020年9月至2024年6月在本校计算机科学与技术专业完成四年制本科学习，修完教学计划规定的全部课程，成绩合格，准予毕业。\n\n学校名称：XX大学\n校长签字：赵校长\n日期：2024年6月30日\n\n学校盖章"
    },
    {
        "name": "赵六",
        "id_card": "510101198812059876",
        "file_type": "入职材料",
        "content": "个人简历\n\n基本信息\n姓名：赵六\n性别：男\n出生日期：1988年12月5日\n身份证号：510101198812059876\n联系电话：13800138000\n电子邮箱：zhaoliu@email.com\n\n教育背景\n2007年9月 - 2011年6月  XX大学  机械工程专业  本科\n\n工作经历\n2011年7月 - 2020年12月  XX公司  机械工程师\n2021年1月 - 2024年3月   XX科技公司  高级机械工程师\n\n技能特长\n- 机械设计与制造\n- CAD/CAM软件操作\n- 项目管理\n\n求职意向\n期望职位：机械设计工程师\n期望薪资：面议\n\n日期：2024年4月1日"
    },
    {
        "name": "孙七",
        "id_card": "320101199503123456",
        "file_type": "体检报告",
        "content": "入职体检报告\n\n姓名：孙七\n性别：女\n年龄：29岁\n身份证号：320101199503123456\n\n体检单位：XX社区卫生服务中心\n体检日期：2024年4月10日\n\n体检项目及结果：\n\n1. 身高：165cm\n2. 体重：55kg\n3. 血压：110/70mmHg\n4. 心率：75次/分\n5. 视力：左眼1.0，右眼1.0\n6. 血常规：各项指标正常\n7. 尿常规：各项指标正常\n8. 肝功能：各项指标正常\n9. 肾功能：各项指标正常\n10. 胸部X光：未见异常\n11. 心电图：窦性心律，正常心电图\n\n体检结论：\n身体状况良好，符合入职要求。\n\n医生签字：李医生\n日期：2024年4月11日\n\n体检单位盖章"
    },
    {
        "name": "周八",
        "id_card": "330101198706257890",
        "file_type": "证书",
        "content": "专业技术资格证书\n\n证书编号：ZJ20240500123\n\n姓名：周八\n性别：男\n出生年月：1987年6月\n身份证号：330101198706257890\n\n经XX省人力资源和社会保障厅审核，确认周八同志具备中级工程师资格。\n\n资格名称：工程师\n专业：电子工程\n取得时间：2024年5月15日\n\n发证单位：XX省人力资源和社会保障厅\n发证日期：2024年5月20日\n\n证书专用章"
    },
    {
        "name": "吴九",
        "id_card": "350101199309182345",
        "file_type": "入职材料",
        "content": "员工信息表\n\n公司名称：XX科技有限公司\n\n一、基本信息\n姓名：吴九\n性别：男\n民族：汉\n出生日期：1993年9月18日\n身份证号：350101199309182345\n政治面貌：群众\n婚姻状况：未婚\n\n二、联系方式\n手机号码：13900139000\n电子邮箱：wujiu@email.com\n现住址：XX市XX区XX路XX号\n\n三、教育背景\n2012年9月 - 2016年6月  XX理工大学  软件工程专业  本科\n\n四、工作经历\n2016年7月 - 2023年12月  XX软件公司  软件工程师\n\n五、紧急联系人\n姓名：吴父\n关系：父亲\n联系电话：13800138001\n\n六、其他信息\n是否有竞业限制：否\n是否有犯罪记录：否\n\n填表日期：2024年4月15日\n本人签字：吴九"
    },
    {
        "name": "郑十",
        "id_card": "370101198911226789",
        "file_type": "体检报告",
        "content": "年度健康体检报告\n\n报告编号：202404200008\n\n姓名：郑十\n性别：女\n年龄：35岁\n身份证号：370101198911226789\n\n体检单位：XX体检中心\n体检日期：2024年4月20日\n\n一、一般检查\n身高：162cm\n体重：58kg\n体质指数（BMI）：22.1（正常）\n血压：120/80mmHg（正常）\n\n二、实验室检查\n1. 血常规：各项指标在正常范围内\n2. 生化检查：\n   - 血糖：5.2mmol/L（正常）\n   - 总胆固醇：4.8mmol/L（正常）\n   - 甘油三酯：1.2mmol/L（正常）\n3. 肝功能：各项指标正常\n4. 肾功能：各项指标正常\n\n三、辅助检查\n1. 心电图：正常\n2. 胸部X光：心肺未见异常\n3. 腹部B超：肝、胆、胰、脾、双肾未见明显异常\n\n四、体检结论\n总体健康状况良好。建议保持良好的生活习惯，定期进行健康体检。\n\n医生：陈医生\n日期：2024年4月21日"
    },
    {
        "name": "冯一一",
        "id_card": "420101199102141234",
        "file_type": "证书",
        "content": "职业资格证书\n\n证书编号：ZYZG20240600045\n\n持证人信息\n姓名：冯一一\n性别：女\n出生年月：1991年2月\n身份证号：420101199102141234\n\n资格信息\n职业（工种）：人力资源管理师\n技能等级：二级（技师）\n理论知识考核成绩：85分\n操作技能考核成绩：90分\n综合评审成绩：88分\n\n发证机关\nXX省职业技能鉴定指导中心\n发证日期：2024年6月10日\n\n有效期限：2024年6月10日至2029年6月9日\n\n证书专用章"
    },
    {
        "name": "陈一二",
        "id_card": "430101199407285678",
        "file_type": "入职材料",
        "content": "新员工入职申请表\n\n申请部门：市场部\n申请职位：市场经理\n\n一、个人信息\n姓名：陈一二\n性别：男\n出生日期：1994年7月28日\n身份证号：430101199407285678\n国籍：中国\n民族：汉\n政治面貌：党员\n\n二、联系方式\n手机：13700137000\n邮箱：chenyier@email.com\n住址：XX市XX区XX街道XX小区\n\n三、教育经历\n2012年9月 - 2016年6月  XX大学  市场营销专业  本科\n2016年9月 - 2018年6月  XX大学  工商管理专业  硕士\n\n四、工作经历\n2018年7月 - 2021年3月  XX贸易公司  市场专员\n2021年4月 - 2024年2月  XX电商公司  市场主管\n\n五、技能与证书\n- 英语六级\n- 计算机二级\n- 营销师职业资格证书\n\n六、求职意向\n期望薪资：15000-20000元/月\n可入职时间：2024年5月1日\n\n七、其他信息\n是否接受加班：是\n是否接受出差：是\n\n声明：以上信息均属实，如有虚假，愿承担相应责任。\n\n申请人签字：陈一二\n日期：2024年4月25日"
    }
]

def load_chinese_font(font_size):
    """
    尝试加载多种可能的中文字体
    """
    # 常见的中文字体路径（按优先级排序）
    font_paths = [
        # macOS系统字体
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/华文细黑.ttc",
        "/System/Library/Fonts/华文黑体.ttc",
        # Windows系统字体（通过Wine或跨平台环境）
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        # Linux系统字体
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    
    for font_path in font_paths:
        try:
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, font_size)
                print(f"成功加载字体: {font_path} (字号: {font_size})")
                return font
        except Exception as e:
            continue
    
    # 如果所有字体都加载失败，尝试使用默认字体
    print("警告: 无法加载中文字体，将使用默认字体（可能无法正确显示中文）")
    return ImageFont.load_default()

def generate_test_image(employee, output_path):
    """
    生成包含员工信息的测试图像
    使用更大的字号和更清晰的字体，提高OCR识别准确率
    """
    # 创建A4尺寸的图像（2480 x 3508像素，300 DPI）
    img_width = 2480
    img_height = 3508
    background_color = (255, 255, 255)  # 白色
    img = Image.new('RGB', (img_width, img_height), background_color)
    draw = ImageDraw.Draw(img)
    
    # 加载不同字号的中文字体
    print(f"\n正在为文件生成字体...")
    font_title = load_chinese_font(120)       # 标题：120号
    font_keyword = load_chinese_font(100)     # 关键字：100号（姓名、身份证号）
    font_large = load_chinese_font(80)        # 大字体：80号
    font_medium = load_chinese_font(60)      # 中字体：60号
    
    # 文本颜色
    text_color = (0, 0, 0)  # 纯黑色，提高对比度
    
    # 边距设置
    margin_left = 200
    margin_top = 150
    
    # 绘制标题
    title = f"{employee['file_type']}"
    # 计算标题居中位置
    title_bbox = draw.textbbox((0, 0), title, font=font_title)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((img_width - title_width) // 2, margin_top), title, fill=text_color, font=font_title)
    
    # 绘制分隔线
    line_y = margin_top + 180
    draw.line([(margin_left, line_y), (img_width - margin_left, line_y)], fill=text_color, width=6)
    
    # 特别突出显示姓名和身份证号
    # 这是OCR识别的关键信息
    y_position = line_y + 100
    
    # 绘制姓名（使用最大的字体）
    name_line = f"姓名: {employee['name']}"
    draw.text((margin_left, y_position), name_line, fill=text_color, font=font_keyword)
    y_position += 150
    
    # 绘制身份证号
    id_line = f"身份证号: {employee['id_card']}"
    draw.text((margin_left, y_position), id_line, fill=text_color, font=font_keyword)
    y_position += 150
    
    # 绘制分隔线
    draw.line([(margin_left, y_position), (img_width - margin_left, y_position)], fill=text_color, width=4)
    y_position += 100
    
    # 绘制其他内容
    lines = employee['content'].split('\n')
    line_height = 90
    
    for line in lines:
        # 跳过已经绘制的姓名和身份证号行
        if '姓名' in line or '身份证号' in line:
            continue
        
        # 特殊处理其他关键字行
        if '入职' in line or '体检' in line or '证书' in line or '性别' in line or '出生日期' in line:
            draw.text((margin_left, y_position), line, fill=text_color, font=font_large)
        else:
            draw.text((margin_left, y_position), line, fill=text_color, font=font_medium)
        
        y_position += line_height
        
        # 防止文本超出图像范围
        if y_position > img_height - 150:
            break
    
    # 不添加噪点，保持图像清晰
    # 实际使用时，扫描件可能会有噪点，但为了测试OCR功能，我们先使用清晰的图像
    
    # 保存图像（使用最高质量）
    img.save(output_path, 'JPEG', quality=100)
    print(f"生成测试文件: {output_path}")
    print(f"图像尺寸: {img_width} x {img_height} 像素")
    print(f"标题字号: 120, 关键字字号: 100, 大字体: 80, 中字体: 60")

def generate_all_test_files():
    """
    生成所有测试文件
    """
    # 获取当前目录
    base_dir = os.path.dirname(os.path.abspath(__file__))
    messy_folder = os.path.join(base_dir, 'messy_folder')
    
    # 确保杂乱文件夹存在
    if not os.path.exists(messy_folder):
        os.makedirs(messy_folder)
    
    # 生成10个测试文件
    print(f"开始生成10个测试文件到: {messy_folder}")
    print("=" * 80)
    
    for i, employee in enumerate(test_employees, 1):
        # 生成随机文件名，模拟乱码或日期命名的文件
        # 格式: 随机日期_随机数字.jpg
        random_date = f"{random.randint(2020, 2024)}{random.randint(1, 12):02d}{random.randint(1, 28):02d}"
        random_number = f"{random.randint(1000, 9999)}"
        filename = f"{random_date}_{random_number}.jpg"
        
        output_path = os.path.join(messy_folder, filename)
        
        # 生成图像
        generate_test_image(employee, output_path)
        
        # 输出文件信息
        print(f"\n  文件 {i}:")
        print(f"    原始文件名: {filename}")
        print(f"    员工姓名: {employee['name']}")
        print(f"    身份证号: {employee['id_card']}")
        print(f"    文件类型: {employee['file_type']}")
    
    print("\n" + "=" * 80)
    print(f"成功生成 {len(test_employees)} 个测试文件！")
    print(f"文件位置: {messy_folder}")
    print("\n现在可以运行以下命令来处理这些文件:")
    print("  python main.py --process")

if __name__ == "__main__":
    generate_all_test_files()
