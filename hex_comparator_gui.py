#!/usr/bin/env python
# -*- coding: utf-8 -*-

import re
import os
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import webbrowser

# 检查是否在Windows系统上运行
IS_WINDOWS = os.name == 'nt'

# 如果在Windows系统上，尝试导入colorama库以支持ANSI颜色
COLORAMA_ENABLED = False
if IS_WINDOWS:
    try:
        import colorama
        colorama.init()
        COLORAMA_ENABLED = True
    except ImportError:
        COLORAMA_ENABLED = False

# 定义颜色
COLORS = {
    'NORMAL': '#000000',  # 黑色
    'RED': '#FF0000',      # 红色
    'GREEN': '#008000',    # 绿色
    'BLUE': '#0000FF',     # 蓝色
    'PURPLE': '#800080',   # 紫色
    'CYAN': '#008080',     # 青色
    'YELLOW': '#808000',   # 黄色
}

def is_valid_hex(hex_str):
    """
    验证输入的字符串是否为有效的十六进制格式
    支持通配符(??)作为有效字符
    
    参数:
        hex_str (str): 要验证的十六进制字符串
        
    返回:
        bool: 如果是有效的十六进制字符串则返回True，否则返回False
    """
    # 移除所有空格
    hex_str = hex_str.replace(" ", "")
    
    # 如果字符串包含通配符(??)
    if "??" in hex_str:
        # 将所有通配符替换为临时占位符，以便正则检查
        temp_str = hex_str.replace("??", "00")
        # 检查替换后的字符串是否只包含十六进制字符
        return bool(re.match(r'^[0-9A-Fa-f]+$', temp_str))
    else:
        # 检查是否只包含十六进制字符
        return bool(re.match(r'^[0-9A-Fa-f]+$', hex_str))

def normalize_hex_string(hex_str):
    """
    标准化十六进制字符串，确保每个字节之间有一个空格
    支持通配符(??)作为特殊字符
    
    参数:
        hex_str (str): 要标准化的十六进制字符串
        
    返回:
        str: 标准化后的十六进制字符串
    """
    # 移除所有空格
    hex_str = hex_str.replace(" ", "")
    
    # 处理包含通配符的情况
    if "??" in hex_str:
        # 临时替换通配符为不会出现在十六进制中的标记
        temp_str = hex_str.replace("??", "##")
        # 每两个字符添加一个空格
        normalized = ' '.join([temp_str[i:i+2] for i in range(0, len(temp_str), 2)])
        # 恢复通配符
        return normalized.replace("##", "??")
    else:
        # 每两个字符添加一个空格
        return ' '.join([hex_str[i:i+2] for i in range(0, len(hex_str), 2)])

def compare_hex_arrays(hex_str1, hex_str2):
    """
    比较两个十六进制字符串，标记出不同的字节
    如果输入中有通配符(??)，则结果中对应位置也为通配符
    
    参数:
        hex_str1 (str): 第一个十六进制字符串，以空格分隔
        hex_str2 (str): 第二个十六进制字符串，以空格分隔
        
    返回:
        tuple: (标记了不同字节的十六进制字符串，不同字节的索引列表，不同字节的数量)
    """
    try:
        # 将十六进制字符串分割成列表
        hex_list1 = hex_str1.split()
        hex_list2 = hex_str2.split()
        
        # 检查两个列表长度是否一致
        if len(hex_list1) != len(hex_list2):
            return "错误：两个十六进制数组长度不一致", [], 0
        
        # 比较每个字节，如果不同则用'??'替换
        result = []
        diff_indices = []
        diff_count = 0
        
        for i in range(len(hex_list1)):
            # 如果任一输入是通配符(??)，则结果也是通配符
            if hex_list1[i] == "??" or hex_list2[i] == "??":
                result.append("??")
                diff_indices.append(i)
                diff_count += 1
            # 否则正常比较
            elif hex_list1[i].upper() != hex_list2[i].upper():  # 忽略大小写
                result.append("??")
                diff_indices.append(i)
                diff_count += 1
            else:
                result.append(hex_list1[i].upper())  # 统一使用大写
        
        # 将结果列表转换回字符串
        return " ".join(result), diff_indices, diff_count
    except Exception as e:
        return f"错误：{str(e)}", [], 0

def save_result_to_file(result, diff_indices, diff_count, hex_str1, hex_str2, filename="hex_comparison_result.txt"):
    """
    将比较结果保存到文件
    支持通配符(??)的特殊标记
    
    参数:
        result (str): 比较结果字符串
        diff_indices (list): 不同字节的索引列表
        diff_count (int): 不同字节的数量
        hex_str1 (str): 第一个十六进制字符串
        hex_str2 (str): 第二个十六进制字符串
        filename (str): 保存的文件名
        
    返回:
        bool: 保存成功返回True，否则返回False
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("十六进制数组比较结果\n")
            f.write("====================\n\n")
            
            f.write("数组1: " + hex_str1 + "\n")
            f.write("数组2: " + hex_str2 + "\n\n")
            
            # 检查是否有通配符
            hex_list1 = hex_str1.split()
            hex_list2 = hex_str2.split()
            has_wildcards = any(hex_list1[i] == "??" or hex_list2[i] == "??" for i in diff_indices)
            
            if has_wildcards:
                f.write("比较结果（不同的字节和通配符用'??'标记）:\n")
            else:
                f.write("比较结果（不同的字节用'??'标记）:\n")
            f.write(result + "\n\n")
            
            # 计算实际不同的字节数（排除通配符）
            wildcard_count = sum(1 for i in diff_indices if hex_list1[i] == "??" or hex_list2[i] == "??")
            actual_diff_count = diff_count - wildcard_count
            
            if has_wildcards:
                f.write(f"发现 {actual_diff_count} 个不同的字节，{wildcard_count} 个通配符，位置索引: {diff_indices}\n\n")
            else:
                f.write(f"发现 {diff_count} 个不同的字节，位置索引: {diff_indices}\n\n")
            
            if diff_count > 0:
                f.write("详细比较结果:\n")
                
                f.write("数组1: ")
                for i, byte in enumerate(hex_list1):
                    if i in diff_indices:
                        if byte == "??":
                            f.write(f"*{byte}* ")  # 通配符用*标记
                        else:
                            f.write(f"[{byte}] ")
                    else:
                        f.write(f"{byte} ")
                f.write("\n")
                
                f.write("数组2: ")
                for i, byte in enumerate(hex_list2):
                    if i in diff_indices:
                        if byte == "??":
                            f.write(f"*{byte}* ")  # 通配符用*标记
                        else:
                            f.write(f"[{byte}] ")
                    else:
                        f.write(f"{byte} ")
                f.write("\n")
                
                # 添加通配符说明
                if has_wildcards:
                    f.write("\n注意: *??* 表示输入中的通配符，会匹配任何字节\n")
        
        return True
    except Exception as e:
        return False, str(e)

class HexComparatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("十六进制数组比较工具")
        self.geometry("800x600")
        self.configure(bg="#f0f0f0")
        
        # 设置图标（如果有的话）
        # self.iconbitmap("path/to/icon.ico")
        
        # 创建主框架
        self.main_frame = ttk.Frame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建样式
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 10))
        self.style.configure("TLabel", font=("Arial", 10))
        self.style.configure("Header.TLabel", font=("Arial", 12, "bold"))
        
        # 创建界面元素
        self.create_widgets()
        
        # 绑定事件
        self.bind("<Control-q>", lambda event: self.quit())
        self.bind("<F1>", lambda event: self.show_help())
        
        # 设置窗口最小尺寸
        self.minsize(600, 500)
    
    def create_widgets(self):
        # 创建标题标签
        header_label = ttk.Label(self.main_frame, text="十六进制数组比较工具", style="Header.TLabel")
        header_label.pack(pady=(0, 10))
        
        # 创建输入框架
        input_frame = ttk.LabelFrame(self.main_frame, text="输入")
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 第一个输入框
        ttk.Label(input_frame, text="十六进制数组1:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.hex_input1 = ttk.Entry(input_frame, width=60)
        self.hex_input1.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        # 第二个输入框
        ttk.Label(input_frame, text="十六进制数组2:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.hex_input2 = ttk.Entry(input_frame, width=60)
        self.hex_input2.grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        # 设置输入框架的列权重
        input_frame.columnconfigure(1, weight=1)
        
        # 创建按钮框架
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 比较按钮
        self.compare_button = ttk.Button(button_frame, text="比较", command=self.compare_hex)
        self.compare_button.pack(side=tk.LEFT, padx=5)
        
        # 清除按钮
        self.clear_button = ttk.Button(button_frame, text="清除", command=self.clear_inputs)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # 保存按钮
        self.save_button = ttk.Button(button_frame, text="保存结果", command=self.save_results)
        self.save_button.pack(side=tk.LEFT, padx=5)
        self.save_button.config(state=tk.DISABLED)  # 初始状态为禁用
        
        # 帮助按钮
        self.help_button = ttk.Button(button_frame, text="帮助", command=self.show_help)
        self.help_button.pack(side=tk.LEFT, padx=5)
        
        # 创建示例按钮
        self.example_button = ttk.Button(button_frame, text="加载示例", command=self.load_example)
        self.example_button.pack(side=tk.LEFT, padx=5)
        
        # 创建结果框架
        result_frame = ttk.LabelFrame(self.main_frame, text="比较结果")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建结果文本框
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, width=80, height=20)
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.result_text.config(state=tk.DISABLED)  # 设置为只读
        
        # 创建状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(self.main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM, padx=5)
        
        # 存储比较结果
        self.comparison_result = None
        self.diff_indices = None
        self.diff_count = None
        self.norm_hex_str1 = None
        self.norm_hex_str2 = None
    
    def compare_hex(self):
        # 获取输入
        hex_str1 = self.hex_input1.get().strip()
        hex_str2 = self.hex_input2.get().strip()
        
        # 检查输入是否为空
        if not hex_str1 or not hex_str2:
            messagebox.showerror("错误", "请输入两个十六进制数组")
            return
        
        # 验证输入
        if not is_valid_hex(hex_str1.replace(" ", "")):
            messagebox.showerror("错误", "第一个输入包含无效的十六进制字符")
            return
        
        if not is_valid_hex(hex_str2.replace(" ", "")):
            messagebox.showerror("错误", "第二个输入包含无效的十六进制字符")
            return
        
        # 标准化十六进制字符串
        self.norm_hex_str1 = normalize_hex_string(hex_str1)
        self.norm_hex_str2 = normalize_hex_string(hex_str2)
        
        # 检查是否包含通配符
        has_wildcards = "??" in self.norm_hex_str1 or "??" in self.norm_hex_str2
        
        # 比较两个十六进制数组
        self.comparison_result, self.diff_indices, self.diff_count = compare_hex_arrays(self.norm_hex_str1, self.norm_hex_str2)
        
        # 检查是否有错误
        if isinstance(self.comparison_result, str) and self.comparison_result.startswith("错误"):
            messagebox.showerror("错误", self.comparison_result)
            return
        
        # 清空结果文本框
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        # 显示标准化后的输入
        self.result_text.insert(tk.END, "标准化后的输入:\n", "header")
        self.result_text.insert(tk.END, f"数组1: {self.norm_hex_str1}\n", "array1")
        self.result_text.insert(tk.END, f"数组2: {self.norm_hex_str2}\n\n", "array2")
        
        # 显示比较结果
        if has_wildcards:
            self.result_text.insert(tk.END, "比较结果（不同的字节和通配符用'??'标记）:\n", "header")
        else:
            self.result_text.insert(tk.END, "比较结果（不同的字节用'??'标记）:\n", "header")
        
        self.result_text.insert(tk.END, f"{self.comparison_result}\n\n", "result")
        
        # 计算实际不同的字节数（排除通配符）
        hex_list1 = self.norm_hex_str1.split()
        hex_list2 = self.norm_hex_str2.split()
        wildcard_count = sum(1 for i in self.diff_indices if hex_list1[i] == "??" or hex_list2[i] == "??")
        actual_diff_count = self.diff_count - wildcard_count
        
        # 显示差异统计
        if has_wildcards:
            self.result_text.insert(tk.END, f"发现 {actual_diff_count} 个不同的字节，{wildcard_count} 个通配符，位置索引: {self.diff_indices}\n\n", "stats")
        else:
            self.result_text.insert(tk.END, f"发现 {self.diff_count} 个不同的字节，位置索引: {self.diff_indices}\n\n", "stats")
        
        # 显示详细比较
        if self.diff_count > 0:
            self.result_text.insert(tk.END, "详细比较结果:\n", "header")
            
            # 显示数组1的详细比较
            self.result_text.insert(tk.END, "数组1: ", "array1_label")
            for i, byte in enumerate(hex_list1):
                if i in self.diff_indices:
                    if byte == "??":
                        self.result_text.insert(tk.END, f"{byte} ", "wildcard")
                    else:
                        self.result_text.insert(tk.END, f"{byte} ", "diff")
                else:
                    self.result_text.insert(tk.END, f"{byte} ", "normal")
            
            self.result_text.insert(tk.END, "\n", "normal")
            
            # 显示数组2的详细比较
            self.result_text.insert(tk.END, "数组2: ", "array2_label")
            for i, byte in enumerate(hex_list2):
                if i in self.diff_indices:
                    if byte == "??":
                        self.result_text.insert(tk.END, f"{byte} ", "wildcard")
                    else:
                        self.result_text.insert(tk.END, f"{byte} ", "diff")
                else:
                    self.result_text.insert(tk.END, f"{byte} ", "normal")
            
            self.result_text.insert(tk.END, "\n\n", "normal")
            
            # 添加通配符说明
            if has_wildcards:
                self.result_text.insert(tk.END, "注意: 紫色标记的 ?? 表示输入中的通配符，会匹配任何字节\n", "note")
        
        # 设置文本标签颜色
        self.result_text.tag_configure("header", foreground=COLORS['CYAN'], font=("Arial", 10, "bold"))
        self.result_text.tag_configure("array1", foreground=COLORS['BLUE'])
        self.result_text.tag_configure("array2", foreground=COLORS['BLUE'])
        self.result_text.tag_configure("array1_label", foreground=COLORS['BLUE'], font=("Arial", 10, "bold"))
        self.result_text.tag_configure("array2_label", foreground=COLORS['BLUE'], font=("Arial", 10, "bold"))
        self.result_text.tag_configure("result", foreground=COLORS['YELLOW'])
        self.result_text.tag_configure("stats", foreground=COLORS['PURPLE'])
        self.result_text.tag_configure("diff", foreground=COLORS['RED'])
        self.result_text.tag_configure("wildcard", foreground=COLORS['PURPLE'])
        self.result_text.tag_configure("normal", foreground=COLORS['NORMAL'])
        self.result_text.tag_configure("note", foreground=COLORS['YELLOW'])
        
        # 设置结果文本框为只读
        self.result_text.config(state=tk.DISABLED)
        
        # 启用保存按钮
        self.save_button.config(state=tk.NORMAL)
        
        # 更新状态栏
        self.status_var.set(f"比较完成，发现 {self.diff_count} 个差异")
    
    def clear_inputs(self):
        # 清空输入框
        self.hex_input1.delete(0, tk.END)
        self.hex_input2.delete(0, tk.END)
        
        # 清空结果文本框
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.config(state=tk.DISABLED)
        
        # 禁用保存按钮
        self.save_button.config(state=tk.DISABLED)
        
        # 重置比较结果
        self.comparison_result = None
        self.diff_indices = None
        self.diff_count = None
        self.norm_hex_str1 = None
        self.norm_hex_str2 = None
        
        # 更新状态栏
        self.status_var.set("已清除所有输入")
    
    def save_results(self):
        # 检查是否有比较结果
        if not self.comparison_result:
            messagebox.showerror("错误", "没有可保存的比较结果")
            return
        
        # 打开文件对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            initialfile="hex_comparison_result.txt"
        )
        
        # 如果用户取消，则返回
        if not file_path:
            return
        
        # 保存结果
        success = save_result_to_file(
            self.comparison_result,
            self.diff_indices,
            self.diff_count,
            self.norm_hex_str1,
            self.norm_hex_str2,
            file_path
        )
        
        # 显示保存结果
        if success:
            messagebox.showinfo("成功", f"结果已保存到文件: {file_path}")
            self.status_var.set(f"结果已保存到: {file_path}")
        else:
            messagebox.showerror("错误", f"保存结果到文件时出错: {success[1]}")
    
    def show_help(self):
        # 创建帮助窗口
        help_window = tk.Toplevel(self)
        help_window.title("帮助信息")
        help_window.geometry("600x400")
        help_window.transient(self)  # 设置为主窗口的子窗口
        help_window.grab_set()  # 模态窗口
        
        # 创建帮助文本框
        help_text = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, width=70, height=20)
        help_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 帮助内容
        help_content = """
十六进制数组比较工具 - 帮助信息
=============================

功能说明:
  此工具用于比较两个十六进制数组，并标记出它们之间的差异。

输入格式:
  1. 十六进制数组可以是空格分隔的格式（如 'FF FF 7F'）或连续格式（如 'FFFF7F'）
  2. 程序会自动标准化输入，将连续格式转换为空格分隔格式
  3. 支持通配符(??)作为特殊字符，通配符会匹配任何字节

使用方法:
  1. 在"十六进制数组1"和"十六进制数组2"输入框中输入要比较的十六进制数组
  2. 点击"比较"按钮进行比较
  3. 比较结果会显示在下方的结果区域
  4. 点击"保存结果"按钮可将结果保存到文件
  5. 点击"清除"按钮可清空所有输入和结果
  6. 点击"加载示例"按钮可加载示例数据

快捷键:
  F1: 显示帮助信息
  Ctrl+Q: 退出程序

结果说明:
  1. 比较结果中，不同的字节会用'??'标记
  2. 详细比较结果中，不同的字节会用红色标记
  3. 通配符(??)会用紫色标记
        """
        
        # 插入帮助内容
        help_text.insert(tk.END, help_content)
        help_text.config(state=tk.DISABLED)  # 设置为只读
        
        # 创建关闭按钮
        close_button = ttk.Button(help_window, text="关闭", command=help_window.destroy)
        close_button.pack(pady=10)
    
    def load_example(self):
        # 加载示例数据
        self.hex_input1.delete(0, tk.END)
        self.hex_input1.insert(0, "FF FF FF 7F FF FF FF 7F")
        
        self.hex_input2.delete(0, tk.END)
        self.hex_input2.insert(0, "FF FF FF 7F FF 00 FF 7F")
        
        # 自动执行比较
        self.compare_hex()
        
        # 更新状态栏
        self.status_var.set("已加载示例数据并执行比较")

if __name__ == "__main__":
    try:
        app = HexComparatorApp()
        app.mainloop()
    except Exception as e:
        messagebox.showerror("错误", f"程序出错: {str(e)}")