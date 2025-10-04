#!/usr/bin/env python
# -*- coding: utf-8 -*-

import re
import sys
import os
import argparse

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

# 定义ANSI颜色代码
COLORS = {
    'RESET': '\033[0m',
    'RED': '\033[91m',
    'GREEN': '\033[92m',
    'YELLOW': '\033[93m',
    'BLUE': '\033[94m',
    'PURPLE': '\033[95m',
    'CYAN': '\033[96m',
    'WHITE': '\033[97m',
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

def print_colored(text, color='WHITE', end='\n'):
    """
    打印彩色文本
    
    参数:
        text (str): 要打印的文本
        color (str): 颜色名称，必须是COLORS字典中的一个键
        end (str): 打印结束符，默认为换行
    """
    # 在Windows系统上且没有安装colorama库时，不使用颜色代码
    if IS_WINDOWS and not COLORAMA_ENABLED:
        print(text, end=end)
    else:
        color_code = COLORS.get(color, COLORS['WHITE'])
        print(f"{color_code}{text}{COLORS['RESET']}", end=end)

def print_hex_diff(hex_str1, hex_str2, diff_indices):
    """
    打印两个十六进制字符串的差异，高亮显示不同的字节
    通配符(??)会用特殊颜色标记
    
    参数:
        hex_str1 (str): 第一个十六进制字符串
        hex_str2 (str): 第二个十六进制字符串
        diff_indices (list): 不同字节的索引列表
    """
    hex_list1 = hex_str1.split()
    hex_list2 = hex_str2.split()
    
    print_colored("\n详细比较结果:", 'CYAN')
    print_colored("数组1: ", 'BLUE', end='')
    
    for i, byte in enumerate(hex_list1):
        if i in diff_indices:
            # 如果是通配符，用紫色显示
            if byte == "??":
                print_colored(byte, 'PURPLE', end=' ')
            else:
                print_colored(byte, 'RED', end=' ')
        else:
            print(byte, end=' ')
    
    print()
    print_colored("数组2: ", 'BLUE', end='')
    
    for i, byte in enumerate(hex_list2):
        if i in diff_indices:
            # 如果是通配符，用紫色显示
            if byte == "??":
                print_colored(byte, 'PURPLE', end=' ')
            else:
                print_colored(byte, 'RED', end=' ')
        else:
            print(byte, end=' ')
    
    print()
    
    # 添加通配符说明
    if any(hex_list1[i] == "??" or hex_list2[i] == "??" for i in diff_indices):
        print_colored("\n注意: ", 'YELLOW', end='')
        print("紫色标记的 ", end='')
        print_colored("??", 'PURPLE', end=' ')
        print("表示输入中的通配符，会匹配任何字节")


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
        with open(filename, 'w') as f:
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
        
        print_colored(f"\n结果已保存到文件: {filename}", 'GREEN')
        return True
    except Exception as e:
        print_colored(f"\n保存结果到文件时出错: {str(e)}", 'RED')
        return False

def process_hex_comparison(hex_str1, hex_str2, save_to_file=False):
    """
    处理十六进制比较逻辑
    支持通配符(??)作为特殊字符
    
    参数:
        hex_str1 (str): 第一个十六进制字符串
        hex_str2 (str): 第二个十六进制字符串
        save_to_file (bool): 是否将结果保存到文件
        
    返回:
        bool: 处理成功返回True，否则返回False
    """
    # 标准化输入
    if not is_valid_hex(hex_str1.replace(" ", "")):
        print_colored("\n错误：第一个输入包含无效的十六进制字符", 'RED')
        return False
    
    if not is_valid_hex(hex_str2.replace(" ", "")):
        print_colored("\n错误：第二个输入包含无效的十六进制字符", 'RED')
        return False
    
    # 标准化十六进制字符串
    norm_hex_str1 = normalize_hex_string(hex_str1)
    norm_hex_str2 = normalize_hex_string(hex_str2)
    
    # 检查是否包含通配符
    has_wildcards = "??" in norm_hex_str1 or "??" in norm_hex_str2
    
    # 比较两个十六进制数组
    result, diff_indices, diff_count = compare_hex_arrays(norm_hex_str1, norm_hex_str2)
    
    # 检查是否有错误
    if result.startswith("错误"):
        print_colored(f"\n{result}", 'RED')
        return False
    
    # 输出结果
    if has_wildcards:
        print_colored("\n比较结果（不同的字节和通配符用'??'标记）:", 'YELLOW')
    else:
        print_colored("\n比较结果（不同的字节用'??'标记）:", 'YELLOW')
    print(result)
    
    # 计算实际不同的字节数（排除通配符）
    hex_list1 = norm_hex_str1.split()
    hex_list2 = norm_hex_str2.split()
    wildcard_count = sum(1 for i in diff_indices if hex_list1[i] == "??" or hex_list2[i] == "??")
    actual_diff_count = diff_count - wildcard_count
    
    if has_wildcards:
        print_colored(f"\n发现 {actual_diff_count} 个不同的字节，{wildcard_count} 个通配符，位置索引: {diff_indices}", 'PURPLE')
    else:
        print_colored(f"\n发现 {diff_count} 个不同的字节，位置索引: {diff_indices}", 'PURPLE')
    
    # 打印详细比较
    if diff_count > 0:
        print_hex_diff(norm_hex_str1, norm_hex_str2, diff_indices)
    
    # 保存结果到文件
    if save_to_file:
        save_result_to_file(result, diff_indices, diff_count, norm_hex_str1, norm_hex_str2)
    
    return True

def parse_args():
    """
    解析命令行参数
    
    返回:
        tuple: (hex_str1, hex_str2, save_to_file, help_requested, use_gui)
    """
    parser = argparse.ArgumentParser(description="十六进制数组比较工具")
    parser.add_argument("-g", "--gui", action="store_true", help="启动图形界面")
    parser.add_argument("-s", "--save", action="store_true", help="将比较结果保存到文件")
    parser.add_argument("hex_str1", nargs="?", default="", help="第一个十六进制数组")
    parser.add_argument("hex_str2", nargs="?", default="", help="第二个十六进制数组")
    
    # 解析参数
    args = parser.parse_args()
    
    # argparse会自动处理-h/--help参数，所以这里不需要单独检查
    # 如果用户使用了-h/--help，程序会显示帮助并退出
    return args.hex_str1, args.hex_str2, args.save, False, args.gui

def show_help():
    """
    显示帮助信息
    """
    print_colored("十六进制数组比较工具 - 帮助信息", 'CYAN')
    print_colored("=============================", 'CYAN')
    print("\n用法:")
    print(f"  python {sys.argv[0]} [选项] <hex_array1> <hex_array2>")
    
    print("\n选项:")
    print("  -h, --help    显示此帮助信息")
    print("  -s, --save    将比较结果保存到文件")
    print("  -g, --gui     启动图形界面")
    
    print("\n示例:")
    print(f"  python {sys.argv[0]} \"FF FF FF 7F\" \"FF 00 FF 7F\"")
    print(f"  python {sys.argv[0]} -s FFFFFF7F FF00FF7F")
    print(f"  python {sys.argv[0]} -g")
    
    print("\n说明:")
    print("  1. 十六进制数组可以是空格分隔的格式（如 'FF FF 7F'）或连续格式（如 'FFFF7F'）")
    print("  2. 程序会自动标准化输入，将连续格式转换为空格分隔格式")
    print("  3. 比较结果中，不同的字节会用 '??' 标记")
    print("  4. 使用 -s 或 --save 选项可将结果保存到当前目录下的 'hex_comparison_result.txt' 文件中")
    print("  5. 使用 -g 或 --gui 选项可启动图形界面")

def main():
    """
    主函数
    """
    # 如果在Windows系统上且没有colorama库，显示警告
    if IS_WINDOWS and not COLORAMA_ENABLED:
        print("警告: 在Windows系统上运行时，为了显示彩色输出，建议安装colorama库:")
        print("pip install colorama")
        print()
        
    # 解析命令行参数
    hex_str1, hex_str2, save_to_file, _, use_gui = parse_args()
    # argparse会自动处理-h/--help参数并显示帮助
    
    # 启动GUI界面
    if use_gui:
        try:
            # 导入GUI模块
            import hex_comparator_gui
            app = hex_comparator_gui.HexComparatorApp()
            app.mainloop()
            return
        except ImportError:
            print_colored("错误: 无法加载GUI模块，请确保hex_comparator_gui.py文件存在", 'RED')
            return
        except Exception as e:
            print_colored(f"启动GUI界面时出错: {str(e)}", 'RED')
            return
    
    print_colored("十六进制数组比较工具", 'CYAN')
    print_colored("====================", 'CYAN')
    
    # 检查是否从命令行获取了输入
    if hex_str1 and hex_str2:
        print_colored(f"从命令行获取输入:", 'GREEN')
        print_colored(f"数组1: {hex_str1}", 'BLUE')
        print_colored(f"数组2: {hex_str2}", 'BLUE')
    else:
        # 获取用户输入的两个十六进制字符串
        print_colored("\n请输入第一个十六进制数组（以空格分隔或连续字符）:", 'GREEN')
        hex_str1 = input().strip()
        
        print_colored("\n请输入第二个十六进制数组（以空格分隔或连续字符）:", 'GREEN')
        hex_str2 = input().strip()
        
        # 询问是否保存到文件
        print_colored("\n是否将结果保存到文件? (y/n):", 'GREEN')
        save_response = input().strip().lower()
        save_to_file = save_response in ['y', 'yes', '是', '是的']
    
    # 处理十六进制比较
    process_hex_comparison(hex_str1, hex_str2, save_to_file)

def show_example():
    """
    显示示例用法
    """
    print_colored("\n示例用法:", 'CYAN')
    print_colored("示例1: 比较两个十六进制数组", 'GREEN')
    print("输入1: FF FF FF 7F FF FF FF 7F")
    print("输入2: FF FF FF 7F FF 00 FF 7F")
    print_colored("结果: FF FF FF 7F FF ?? FF 7F", 'YELLOW')
    
    print_colored("\n示例2: 连续输入格式也支持", 'GREEN')
    print("输入1: FFFFFF7FFFFFFF7F")
    print("输入2: FFFFFF7FFF00FF7F")
    print_colored("结果: FF FF FF 7F FF ?? FF 7F", 'YELLOW')
    
    print_colored("\n命令行用法:", 'CYAN')
    print(f"python {sys.argv[0]} <hex_array1> <hex_array2>")
    print_colored("例如:", 'GREEN')
    print(f"python {sys.argv[0]} \"FF FF FF 7F\" \"FF 00 FF 7F\"")
    print(f"python {sys.argv[0]} FFFFFF7F FF00FF7F")

if __name__ == "__main__":
    # 解析命令行参数，只获取GUI模式标志
    _, _, _, _, use_gui = parse_args()
    
    try:
        if use_gui:
            # 直接运行主程序，不显示示例
            main()
        else:
            # 显示示例用法
            show_example()
            # 运行主程序
            main()
    except KeyboardInterrupt:
        print_colored("\n程序被用户中断", 'YELLOW')
    except Exception as e:
        print_colored(f"\n程序出错: {str(e)}", 'RED')
    finally:
        # 如果不是GUI模式，等待用户按键退出
        if not use_gui:
            print_colored("\n按任意键退出...", 'CYAN')
            input()