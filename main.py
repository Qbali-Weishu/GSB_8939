import os
import sys
import argparse

# 添加src目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.file_processor import FileProcessor

def main():
    """
    主函数：OCR文件识别工具入口
    """
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description='OCR文件识别工具 - 自动识别员工文件并归类',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  python main.py --process              # 处理杂乱文件夹中的所有文件（默认使用Tesseract）
  python main.py --use-both --process   # 同时使用Tesseract和EasyOCR处理（提高识别率）
  python main.py --use-easyocr --process  # 只使用EasyOCR处理文件
  python main.py --debug --process      # 处理文件并显示详细的识别过程
  python main.py --list-employees       # 列出所有员工文件夹
  python main.py --list-failed          # 列出所有失败文件
        '''
    )
    
    # 定义命令行参数
    parser.add_argument('--process', action='store_true', 
                        help='处理杂乱文件夹中的所有文件')
    parser.add_argument('--list-employees', action='store_true',
                        help='列出所有员工文件夹及其内容')
    parser.add_argument('--list-failed', action='store_true',
                        help='列出所有失败文件')
    parser.add_argument('--use-tesseract', action='store_true', default=True,
                        help='使用Tesseract OCR引擎（默认启用）')
    parser.add_argument('--use-easyocr', action='store_true', default=False,
                        help='使用EasyOCR引擎（默认禁用）')
    parser.add_argument('--use-both', action='store_true', default=False,
                        help='同时使用Tesseract和EasyOCR引擎（提高识别率）')
    parser.add_argument('--debug', action='store_true', default=False,
                        help='启用调试模式，显示详细的识别过程')
    parser.add_argument('--messy-folder', type=str, default='messy_folder',
                        help='杂乱文件夹路径（默认: messy_folder）')
    parser.add_argument('--employee-folders', type=str, default='employee_folders',
                        help='员工文件夹路径（默认: employee_folders）')
    parser.add_argument('--failed-files', type=str, default='failed_files',
                        help='失败文件路径（默认: failed_files）')
    
    # 解析参数
    args = parser.parse_args()
    
    # 获取绝对路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    messy_folder = os.path.join(base_dir, args.messy_folder)
    employee_folders = os.path.join(base_dir, args.employee_folders)
    failed_files = os.path.join(base_dir, args.failed_files)
    
    # 处理--use-both参数
    if args.use_both:
        use_tesseract = True
        use_easyocr = True
    else:
        use_tesseract = args.use_tesseract
        use_easyocr = args.use_easyocr
    
    # 创建文件处理器
    processor = FileProcessor(
        messy_folder=messy_folder,
        employee_folders=employee_folders,
        failed_files=failed_files,
        use_tesseract=use_tesseract,
        use_easyocr=use_easyocr,
        debug=args.debug
    )
    
    # 执行相应操作
    if args.process:
        # 处理所有文件
        processor.process_all_files()
        
        # 处理完成后显示结果
        print("\n处理完成后的状态:")
        processor.list_employee_folders()
        processor.list_failed_files()
        
    elif args.list_employees:
        # 列出员工文件夹
        processor.list_employee_folders()
        
    elif args.list_failed:
        # 列出失败文件
        processor.list_failed_files()
        
    else:
        # 如果没有指定操作，显示帮助信息
        parser.print_help()
        
        print("\n" + "=" * 60)
        print("提示: 请指定操作参数")
        print("=" * 60)
        print("\n常用操作:")
        print("  1. 处理文件（默认Tesseract）: python main.py --process")
        print("  2. 处理文件（双引擎提高识别率）: python main.py --use-both --process")
        print("  3. 处理文件并显示详细过程: python main.py --debug --process")
        print("  4. 查看员工文件夹: python main.py --list-employees")
        print("  5. 查看失败文件: python main.py --list-failed")
        print("\n高级选项:")
        print("  - 只使用EasyOCR: python main.py --use-easyocr --process")
        print("  - 指定文件夹路径: python main.py --process --messy-folder /path/to/folder")

if __name__ == "__main__":
    main()
