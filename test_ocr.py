import os
import sys

# 添加src目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ocr_core import OCRProcessor
from src.file_processor import FileProcessor

def test_ocr_processor():
    """
    测试OCR处理器
    """
    print("测试OCR处理器...")
    
    # 创建OCR处理器
    ocr = OCRProcessor(use_tesseract=True, use_easyocr=False)
    
    # 获取测试文件路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    messy_folder = os.path.join(base_dir, 'messy_folder')
    
    # 获取第一个测试文件
    test_files = [f for f in os.listdir(messy_folder) if f.endswith('.jpg')]
    if not test_files:
        print("没有找到测试文件！")
        return
    
    test_file = os.path.join(messy_folder, test_files[0])
    print(f"测试文件: {test_file}")
    
    # 处理文件
    try:
        name, id_card, file_type = ocr.process_file(test_file)
        print(f"识别结果:")
        print(f"  姓名: {name}")
        print(f"  身份证号: {id_card}")
        print(f"  文件类型: {file_type}")
    except Exception as e:
        print(f"处理错误: {e}")
        import traceback
        traceback.print_exc()

def test_file_processor():
    """
    测试文件处理器
    """
    print("\n测试文件处理器...")
    
    try:
        # 创建文件处理器
        base_dir = os.path.dirname(os.path.abspath(__file__))
        processor = FileProcessor(
            messy_folder=os.path.join(base_dir, 'messy_folder'),
            employee_folders=os.path.join(base_dir, 'employee_folders'),
            failed_files=os.path.join(base_dir, 'failed_files'),
            use_tesseract=True,
            use_easyocr=False
        )
        
        # 处理所有文件
        stats = processor.process_all_files()
        print(f"\n处理统计: {stats}")
        
    except Exception as e:
        print(f"处理错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ocr_processor()
    test_file_processor()
