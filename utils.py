# -*- coding: utf-8 -*-
"""
账单记账管理系统 - 工具函数模块
"""

import datetime

# 每页显示的账单数量
PAGE_SIZE = 10

def validate_bill_type(bill_type):
    """
    验证收支类型是否合法
    参数:
        bill_type: 待验证的收支类型
    返回:
        (is_valid, error_message): 元组，第一个元素是布尔值表示是否合法，第二个是错误信息
    """
    valid_types = ["收入", "支出"]
    if bill_type in valid_types:
        return (True, None)
    else:
        return (False, f"收支类型无效，仅可选: {', '.join(valid_types)}")

def validate_amount(amount_str):
    """
    验证金额输入是否合法
    参数:
        amount_str: 待验证的金额字符串
    返回:
        (is_valid, amount, error_message): 元组，包含是否合法、转换后的金额(如果合法)、错误信息
    """
    if not amount_str:
        return (False, None, "金额不能为空")
    
    try:
        amount = float(amount_str)
        if amount <= 0:
            return (False, None, "金额必须大于0")
        return (True, amount, None)
    except ValueError:
        return (False, None, "金额格式错误，请输入有效的数字（如：100.50）")

def validate_date(date_str):
    """
    验证日期输入是否合法
    参数:
        date_str: 待验证的日期字符串
    返回:
        (is_valid, formatted_date, error_message): 元组，包含是否合法、格式化后的日期(如果合法)、错误信息
    """
    if not date_str:
        # 如果为空，返回今天的日期
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        return (True, today, None)
    
    try:
        # 尝试解析日期
        parsed_date = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = parsed_date.strftime("%Y-%m-%d")
        return (True, formatted_date, None)
    except ValueError:
        return (False, None, "日期格式错误，请使用 YYYY-MM-DD 格式（如：2023-01-01）")

def validate_month(month_str):
    """
    验证月份输入是否合法
    参数:
        month_str: 待验证的月份字符串
    返回:
        (is_valid, formatted_month, error_message): 元组，包含是否合法、格式化后的月份(如果合法)、错误信息
    """
    if not month_str:
        # 如果为空，返回当前月份
        current_month = datetime.datetime.now().strftime("%Y-%m")
        return (True, current_month, None)
    
    try:
        # 尝试解析月份
        parsed_month = datetime.datetime.strptime(month_str, "%Y-%m")
        formatted_month = parsed_month.strftime("%Y-%m")
        return (True, formatted_month, None)
    except ValueError:
        return (False, None, "月份格式错误，请使用 YYYY-MM 格式（如：2023-01）")

def fuzzy_search(bills, keyword, search_fields=None):
    """
    模糊搜索账单
    参数:
        bills: 账单列表
        keyword: 搜索关键词
        search_fields: 要搜索的字段列表，默认为 ["日期", "用途备注"]
    返回:
        匹配的账单列表
    """
    if search_fields is None:
        search_fields = ["日期", "用途备注"]
    
    keyword = keyword.strip().lower()
    if not keyword:
        return bills
    
    matched_bills = []
    for bill in bills:
        for field in search_fields:
            if field in bill and keyword in str(bill[field]).lower():
                matched_bills.append(bill)
                break
    
    return matched_bills

def paginate_bills(bills, page_size=None):
    """
    分页展示账单
    参数:
        bills: 账单列表
        page_size: 每页显示的数量，默认为 PAGE_SIZE
    返回:
        无，直接在控制台输出分页结果
    """
    if page_size is None:
        page_size = PAGE_SIZE
    
    if not bills:
        print("暂无账单记录")
        return
    
    total_bills = len(bills)
    total_pages = (total_bills + page_size - 1) // page_size  # 向上取整
    current_page = 1
    
    while True:
        # 计算当前页的起始和结束索引
        start_index = (current_page - 1) * page_size
        end_index = min(start_index + page_size, total_bills)
        current_bills = bills[start_index:end_index]
        
        # 打印表头
        print("\n" + "-"*90)
        print(f"{'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
        print("-"*90)
        
        # 打印当前页的账单
        for bill in current_bills:
            print(f"{bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
        
        print("-"*90)
        print(f"第 {current_page}/{total_pages} 页 | 共 {total_bills} 条记录 | 每页显示 {page_size} 条")
        
        # 页面导航
        if total_pages == 1:
            # 只有一页，直接返回
            print("\n按回车键返回主菜单...")
            input()
            return
        else:
            # 多页情况，提供导航选项
            print("\n导航选项: [n]下一页 | [p]上一页 | [g]跳转页 | [q]退出")
            choice = input("请选择操作: ").strip().lower()
            
            if choice == "n" or choice == "next":
                if current_page < total_pages:
                    current_page += 1
                else:
                    print("\n已经是最后一页了")
            elif choice == "p" or choice == "prev":
                if current_page > 1:
                    current_page -= 1
                else:
                    print("\n已经是第一页了")
            elif choice == "g" or choice == "go":
                page_input = input("请输入要跳转的页码: ").strip()
                try:
                    page_num = int(page_input)
                    if 1 <= page_num <= total_pages:
                        current_page = page_num
                    else:
                        print(f"\n页码无效，请输入 1-{total_pages} 之间的数字")
                except ValueError:
                    print("\n页码格式错误，请输入有效的数字")
            elif choice == "q" or choice == "quit":
                return
            else:
                print("\n无效选项，请重新选择")

def print_error(message):
    """
    打印错误信息（带格式）
    """
    print(f"\n❌ 错误: {message}")

def print_success(message):
    """
    打印成功信息（带格式）
    """
    print(f"\n✅ 成功: {message}")

def print_info(message):
    """
    打印信息（带格式）
    """
    print(f"\nℹ️ 信息: {message}")

def print_warning(message):
    """
    打印警告信息（带格式）
    """
    print(f"\n⚠️ 警告: {message}")
