import os
import re
import cv2
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import pytesseract
import easyocr

class OCRProcessor:
    def __init__(self, use_tesseract=True, use_easyocr=False, debug=False):
        self.use_tesseract = use_tesseract
        self.use_easyocr = use_easyocr
        self.debug = debug
        
        # 初始化EasyOCR（如果启用）
        if self.use_easyocr:
            if self.debug:
                print("初始化EasyOCR引擎...")
            self.reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
        
        # 姓名正则表达式（中文姓名，2-4个汉字）
        self.name_pattern = re.compile(r'[\u4e00-\u9fa5]{2,4}')
        
        # 身份证号正则表达式
        self.id_card_pattern = re.compile(r'\d{17}[\dXx]|\d{15}')
        
        # 文件类型关键词
        self.file_type_keywords = {
            '入职材料': ['入职', '登记表', '申请表', '简历', '个人信息', '员工信息', '新员工'],
            '体检报告': ['体检', '健康', '检查', '医院', '检验', '体检中心', '体检表'],
            '证书': ['证书', '毕业证', '学位证', '资格证', '职称', '获奖', '职业资格', '专业技术']
        }
        
        # 常见的非姓名字词（用于过滤）
        self.common_non_names = [
            '公司', '医院', '学校', '大学', '学院', '中心', '部门', '科室',
            '项目', '工程', '技术', '产品', '市场', '销售', '人事', '行政',
            '财务', '会计', '经理', '主管', '总监', '员工', '求职者', '患者',
            '医生', '护士', '老师', '学生', '日期', '时间', '编号', '号码',
            '性别', '年龄', '民族', '政治', '面貌', '婚姻', '状况', '学历',
            '专业', '毕业', '院校', '入职', '离职', '转正', '试用期', '合同',
            '工资', '薪资', '福利', '待遇', '部门', '职位', '岗位', '工作',
            '经历', '经验', '技能', '特长', '爱好', '兴趣', '紧急', '联系',
            '关系', '父亲', '母亲', '儿子', '女儿', '哥哥', '姐姐', '弟弟',
            '妹妹', '配偶', '妻子', '丈夫', '本人', '声明', '签字', '盖章',
            '审核', '批准', '同意', '不同意', '备注', '说明', '情况', '原因'
        ]
    
    def preprocess_image(self, image):
        """
        图像预处理，提高OCR识别准确率
        尝试多种预处理方法，选择效果最好的
        """
        # 转换为numpy数组
        img_array = np.array(image)
        
        # 转换为灰度图
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # 方法1: 简单二值化
        _, binary1 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 方法2: 自适应二值化
        binary2 = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # 方法3: 增加对比度
        alpha = 1.5  # 对比度控制
        beta = 0     # 亮度控制
        enhanced = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
        _, binary3 = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 返回多种预处理结果，供后续尝试
        # 优先返回简单二值化，因为它通常效果最好
        return [binary1, binary2, binary3, gray]
    
    def extract_text_from_image(self, image):
        """
        从图像中提取文本
        尝试多种预处理方法和OCR引擎，选择效果最好的
        """
        all_texts = []
        
        # 预处理图像，获取多种预处理结果
        preprocessed_images = self.preprocess_image(image)
        
        # 尝试每种预处理方法
        for i, preprocessed in enumerate(preprocessed_images):
            if self.debug:
                print(f"\n尝试预处理方法 {i+1}...")
            
            # 使用Tesseract OCR
            if self.use_tesseract:
                try:
                    # 尝试不同的Tesseract配置
                    # 配置1: 假设是一个统一的文本块
                    tesseract_text1 = pytesseract.image_to_string(
                        preprocessed, 
                        lang='chi_sim+eng',
                        config='--psm 6'
                    )
                    if tesseract_text1.strip():
                        all_texts.append(tesseract_text1)
                        if self.debug:
                            print(f"  Tesseract (psm 6) 识别到文本: {len(tesseract_text1)} 字符")
                    
                    # 配置2: 自动分割页面
                    tesseract_text2 = pytesseract.image_to_string(
                        preprocessed, 
                        lang='chi_sim+eng',
                        config='--psm 3'
                    )
                    if tesseract_text2.strip():
                        all_texts.append(tesseract_text2)
                        if self.debug:
                            print(f"  Tesseract (psm 3) 识别到文本: {len(tesseract_text2)} 字符")
                            
                except Exception as e:
                    if self.debug:
                        print(f"  Tesseract OCR错误: {e}")
            
            # 使用EasyOCR（如果启用）
            if self.use_easyocr:
                try:
                    easyocr_results = self.reader.readtext(preprocessed)
                    if easyocr_results:
                        easyocr_text = ' '.join([result[1] for result in easyocr_results])
                        all_texts.append(easyocr_text)
                        if self.debug:
                            print(f"  EasyOCR 识别到文本: {len(easyocr_text)} 字符")
                except Exception as e:
                    if self.debug:
                        print(f"  EasyOCR错误: {e}")
        
        # 合并所有识别到的文本
        combined_text = '\n'.join(all_texts)
        
        if self.debug:
            print(f"\n最终合并的文本 ({len(combined_text)} 字符):")
            print("-" * 50)
            print(combined_text[:1000] if len(combined_text) > 1000 else combined_text)
            if len(combined_text) > 1000:
                print(f"... (省略 {len(combined_text) - 1000} 字符)")
            print("-" * 50)
        
        return combined_text
    
    def extract_text_from_pdf(self, pdf_path, first_page_only=True):
        """
        从PDF中提取文本，默认只处理第一页
        """
        try:
            # 将PDF转换为图像
            if first_page_only:
                images = convert_from_path(pdf_path, first_page=1, last_page=1)
            else:
                images = convert_from_path(pdf_path)
            
            all_text = ""
            for image in images:
                text = self.extract_text_from_image(image)
                all_text += text + "\n"
            
            return all_text
        except Exception as e:
            print(f"PDF处理错误: {e}")
            return ""
    
    def extract_name(self, text):
        """
        从文本中提取姓名
        """
        if self.debug:
            print("\n尝试从文本中提取姓名...")
        
        # 查找常见的姓名关键词前后的文本
        name_keywords = [
            '姓名', '申请人', '填表人', '考生', '员工', '求职者', '患者', '体检人',
            '学生', '持证人', '被体检人', '被检查人', '应聘者', '候选人',
            '本人', '个人信息', '基本信息', '个人资料'
        ]
        
        # 策略1: 查找关键词后的姓名（最可靠）
        for keyword in name_keywords:
            # 模式1: 关键词: 姓名
            pattern1 = re.compile(rf'{keyword}[:：\s]+\s*([\u4e00-\u9fa5]{{2,4}})')
            match1 = pattern1.search(text)
            if match1:
                name = match1.group(1)
                # 检查是否是常见的非姓名字词
                if name not in self.common_non_names:
                    if self.debug:
                        print(f"  策略1成功: 找到关键词 '{keyword}' 后的姓名 '{name}'")
                    return name
            
            # 模式2: 关键词姓名（没有冒号）
            pattern2 = re.compile(rf'{keyword}\s*([\u4e00-\u9fa5]{{2,4}})')
            match2 = pattern2.search(text)
            if match2:
                name = match2.group(1)
                if name not in self.common_non_names:
                    if self.debug:
                        print(f"  策略2成功: 找到关键词 '{keyword}' 后的姓名 '{name}'")
                    return name
        
        # 策略2: 查找"学生X"或"患者X"等模式
        patterns = [
            r'学生([\u4e00-\u9fa5]{2,4})',
            r'患者([\u4e00-\u9fa5]{2,4})',
            r'申请人([\u4e00-\u9fa5]{2,4})',
            r'持证人([\u4e00-\u9fa5]{2,4})',
            r'员工([\u4e00-\u9fa5]{2,4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1)
                if name not in self.common_non_names:
                    if self.debug:
                        print(f"  策略3成功: 找到模式 '{pattern}' 中的姓名 '{name}'")
                    return name
        
        # 策略3: 如果没有找到关键词，直接查找可能的姓名
        # 但需要更严格的过滤
        names = self.name_pattern.findall(text)
        
        # 过滤掉常见的非姓名字词
        filtered_names = []
        for name in names:
            if (len(name) >= 2 and len(name) <= 4 and 
                name not in self.common_non_names):
                filtered_names.append(name)
        
        # 去重并保留顺序
        unique_names = []
        seen = set()
        for name in filtered_names:
            if name not in seen:
                seen.add(name)
                unique_names.append(name)
        
        if self.debug:
            print(f"  策略4: 找到 {len(unique_names)} 个可能的姓名候选: {unique_names}")
        
        if unique_names:
            # 返回第一个可能的姓名
            if self.debug:
                print(f"  策略4成功: 选择第一个候选姓名 '{unique_names[0]}'")
            return unique_names[0]
        
        if self.debug:
            print("  所有策略都失败，无法识别姓名")
        return None
    
    def extract_id_card(self, text):
        """
        从文本中提取身份证号
        """
        id_card_matches = self.id_card_pattern.findall(text)
        
        if id_card_matches:
            # 返回第一个找到的身份证号
            return id_card_matches[0]
        
        return None
    
    def determine_file_type(self, text):
        """
        根据文本内容确定文件类型
        """
        for file_type, keywords in self.file_type_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return file_type
        
        # 默认类型
        return '其他材料'
    
    def process_file(self, file_path):
        """
        处理单个文件，提取姓名、身份证号和文件类型
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        text = ""
        
        try:
            if file_ext == '.pdf':
                text = self.extract_text_from_pdf(file_path)
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                image = Image.open(file_path)
                text = self.extract_text_from_image(image)
            else:
                print(f"不支持的文件格式: {file_ext}")
                return None, None, None
            
            # 提取信息
            name = self.extract_name(text)
            id_card = self.extract_id_card(text)
            file_type = self.determine_file_type(text)
            
            return name, id_card, file_type
        except Exception as e:
            print(f"文件处理错误: {e}")
            return None, None, None
