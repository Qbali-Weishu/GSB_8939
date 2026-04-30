import os
import shutil
from datetime import datetime
from src.ocr_core import OCRProcessor

class FileProcessor:
    def __init__(self, messy_folder, employee_folders, failed_files, 
                 use_tesseract=True, use_easyocr=False, debug=False):
        """
        初始化文件处理器
        """
        self.messy_folder = messy_folder
        self.employee_folders = employee_folders
        self.failed_files = failed_files
        self.debug = debug
        self.ocr_processor = OCRProcessor(use_tesseract, use_easyocr, debug)
        
        # 确保目录存在
        self._ensure_directories()
    
    def _ensure_directories(self):
        """
        确保必要的目录存在
        """
        for directory in [self.messy_folder, self.employee_folders, self.failed_files]:
            if not os.path.exists(directory):
                os.makedirs(directory)
    
    def _get_supported_files(self):
        """
        获取杂乱文件夹中所有支持的文件
        """
        supported_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        files = []
        
        for filename in os.listdir(self.messy_folder):
            file_path = os.path.join(self.messy_folder, filename)
            if os.path.isfile(file_path):
                ext = os.path.splitext(filename)[1].lower()
                if ext in supported_extensions:
                    files.append(file_path)
        
        return files
    
    def _generate_new_filename(self, name, file_type, original_ext):
        """
        生成新的文件名：姓名_文件类型.扩展名
        """
        # 清理姓名和文件类型中的非法字符
        clean_name = self._sanitize_filename(name) if name else "未知"
        clean_type = self._sanitize_filename(file_type) if file_type else "材料"
        
        return f"{clean_name}_{clean_type}{original_ext}"
    
    def _sanitize_filename(self, filename):
        """
        清理文件名中的非法字符
        """
        # 移除Windows和Linux中文件名的非法字符
        illegal_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in illegal_chars:
            filename = filename.replace(char, '')
        
        # 移除多余的空格
        filename = ' '.join(filename.split())
        
        return filename
    
    def _get_employee_folder(self, name):
        """
        获取或创建员工文件夹
        """
        if not name:
            name = "未知员工"
        
        clean_name = self._sanitize_filename(name)
        employee_folder = os.path.join(self.employee_folders, clean_name)
        
        # 如果文件夹不存在，创建它
        if not os.path.exists(employee_folder):
            os.makedirs(employee_folder)
        
        return employee_folder
    
    def _move_to_failed(self, file_path, reason=""):
        """
        将文件移动到失败文件夹
        """
        filename = os.path.basename(file_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 在文件名中添加时间戳，避免重名
        name, ext = os.path.splitext(filename)
        new_filename = f"{name}_{timestamp}{ext}"
        
        # 生成失败原因的备注文件
        if reason:
            reason_file = os.path.join(self.failed_files, f"{name}_{timestamp}_原因.txt")
            with open(reason_file, 'w', encoding='utf-8') as f:
                f.write(f"文件: {filename}\n")
                f.write(f"失败原因: {reason}\n")
                f.write(f"处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # 移动文件
        dest_path = os.path.join(self.failed_files, new_filename)
        shutil.move(file_path, dest_path)
        
        print(f"文件处理失败，已移动到失败文件夹: {dest_path}")
        return dest_path
    
    def _move_to_employee_folder(self, file_path, name, file_type):
        """
        将文件移动到员工文件夹并重命名
        """
        original_ext = os.path.splitext(file_path)[1]
        new_filename = self._generate_new_filename(name, file_type, original_ext)
        employee_folder = self._get_employee_folder(name)
        
        # 检查目标文件是否已存在，如果存在则添加计数器
        dest_path = os.path.join(employee_folder, new_filename)
        counter = 1
        while os.path.exists(dest_path):
            name_part, ext_part = os.path.splitext(new_filename)
            new_filename = f"{name_part}_{counter}{ext_part}"
            dest_path = os.path.join(employee_folder, new_filename)
            counter += 1
        
        # 移动文件
        shutil.move(file_path, dest_path)
        
        print(f"文件处理成功:")
        print(f"  原文件: {file_path}")
        print(f"  新文件: {dest_path}")
        print(f"  员工: {name}")
        print(f"  文件类型: {file_type}")
        
        return dest_path
    
    def process_file(self, file_path):
        """
        处理单个文件
        """
        print(f"\n正在处理文件: {os.path.basename(file_path)}")
        
        try:
            # 使用OCR识别文件信息
            name, id_card, file_type = self.ocr_processor.process_file(file_path)
            
            print(f"  识别结果:")
            print(f"    姓名: {name}")
            print(f"    身份证号: {id_card}")
            print(f"    文件类型: {file_type}")
            
            # 检查识别结果
            if name:
                # 识别成功，移动到员工文件夹
                return self._move_to_employee_folder(file_path, name, file_type), "success"
            else:
                # 识别失败，移动到失败文件夹
                reason = "无法识别姓名信息"
                if id_card:
                    reason = f"识别到身份证号({id_card})，但未识别到姓名"
                return self._move_to_failed(file_path, reason), "failed"
                
        except Exception as e:
            # 处理过程中出现错误
            reason = f"处理过程中出现错误: {str(e)}"
            return self._move_to_failed(file_path, reason), "error"
    
    def process_all_files(self):
        """
        处理杂乱文件夹中的所有文件
        """
        print("=" * 60)
        print("开始处理文件...")
        print("=" * 60)
        
        # 获取所有支持的文件
        files = self._get_supported_files()
        
        if not files:
            print("杂乱文件夹中没有找到支持的文件。")
            return {"total": 0, "success": 0, "failed": 0, "error": 0}
        
        print(f"找到 {len(files)} 个文件待处理。\n")
        
        # 处理统计
        stats = {
            "total": len(files),
            "success": 0,
            "failed": 0,
            "error": 0
        }
        
        # 处理每个文件
        for file_path in files:
            _, status = self.process_file(file_path)
            if status == "success":
                stats["success"] += 1
            elif status == "failed":
                stats["failed"] += 1
            else:
                stats["error"] += 1
        
        # 输出处理结果
        print("\n" + "=" * 60)
        print("处理完成!")
        print("=" * 60)
        print(f"  总计文件: {stats['total']}")
        print(f"  处理成功: {stats['success']}")
        print(f"  识别失败: {stats['failed']}")
        print(f"  处理错误: {stats['error']}")
        
        return stats
    
    def list_employee_folders(self):
        """
        列出所有员工文件夹及其内容
        """
        print("\n" + "=" * 60)
        print("员工文件夹列表:")
        print("=" * 60)
        
        if not os.path.exists(self.employee_folders):
            print("员工文件夹目录不存在。")
            return
        
        employee_dirs = [d for d in os.listdir(self.employee_folders) 
                        if os.path.isdir(os.path.join(self.employee_folders, d))]
        
        if not employee_dirs:
            print("当前没有员工文件夹。")
            return
        
        for employee_dir in employee_dirs:
            employee_path = os.path.join(self.employee_folders, employee_dir)
            files = os.listdir(employee_path)
            print(f"\n  员工: {employee_dir}")
            print(f"  文件数量: {len(files)}")
            for i, file in enumerate(files, 1):
                print(f"    {i}. {file}")
    
    def list_failed_files(self):
        """
        列出失败文件夹中的所有文件
        """
        print("\n" + "=" * 60)
        print("失败文件列表:")
        print("=" * 60)
        
        if not os.path.exists(self.failed_files):
            print("失败文件目录不存在。")
            return
        
        files = os.listdir(self.failed_files)
        
        if not files:
            print("当前没有失败文件。")
            return
        
        print(f"失败文件数量: {len(files)}")
        for i, file in enumerate(files, 1):
            print(f"  {i}. {file}")
