# -*- coding: utf-8 -*-
"""
极简账单记账管理系统 - 增强版
"""

import datetime
from utils import (
    validate_bill_type,
    validate_amount,
    validate_date,
    validate_month,
    fuzzy_search,
    paginate_bills,
    print_error,
    print_success,
    print_info,
    print_warning
)

# 存储账单数据的列表，每个账单是一个字典
bills = []

def show_menu():
    """显示主菜单（规整排版格式）"""
    print("\n" + "="*60)
    print("                极简账单记账管理系统")
    print("="*60)
    print("  [1] 添加收支账单")
    print("  [2] 查看全部账单")
    print("  [3] 按日期模糊查询账单")
    print("  [4] 按收支类型查询账单")
    print("  [5] 按用途模糊查询账单")
    print("  [6] 统计月度总收入与总支出")
    print("  [7] 计算月度结余")
    print("  [8] 删除指定账单记录")
    print("  [0] 退出系统")
    print("="*60)
    return input("  请选择操作（0-8）：").strip()

def add_bill():
    """添加收支账单（严格限定收支类型）"""
    print("\n" + "-"*60)
    print("                    添加收支账单")
    print("-"*60)
    
    # 输入日期
    while True:
        date_input = input("\n  请输入日期（格式：YYYY-MM-DD，按回车使用今天）：").strip()
        is_valid, date_str, error_msg = validate_date(date_input)
        if is_valid:
            break
        print_error(error_msg)
    
    # 输入收支类型（严格限定）
    while True:
        print("\n  请选择收支类型：")
        print("  [1] 收入")
        print("  [2] 支出")
        type_choice = input("  请选择（1-2）：").strip()
        
        if type_choice == "1":
            bill_type = "收入"
            break
        elif type_choice == "2":
            bill_type = "支出"
            break
        else:
            # 拦截任意自定义无效输入
            is_valid, error_msg = validate_bill_type(type_choice)
            if is_valid:
                bill_type = type_choice
                break
            else:
                print_error("选择无效，仅可选 [1] 收入 或 [2] 支出")
    
    # 输入金额（完善异常处理）
    while True:
        amount_input = input("\n  请输入金额：").strip()
        try:
            is_valid, amount, error_msg = validate_amount(amount_input)
            if is_valid:
                break
            print_error(error_msg)
        except Exception as e:
            # 捕获所有异常，防止程序崩溃
            print_error(f"金额输入异常：{str(e)}，请重新输入")
    
    # 输入用途备注
    note = input("\n  请输入用途备注：").strip()
    
    # 创建账单字典
    bill = {
        "id": len(bills) + 1,
        "日期": date_str,
        "收支类型": bill_type,
        "金额": amount,
        "用途备注": note
    }
    
    # 添加到列表
    bills.append(bill)
    print("\n" + "-"*60)
    print_success("账单添加成功！")
    print("-"*60)
    print(f"  账单ID:    {bill['id']}")
    print(f"  日期:      {bill['日期']}")
    print(f"  类型:      {bill['收支类型']}")
    print(f"  金额:      ¥{bill['金额']:.2f}")
    print(f"  备注:      {bill['用途备注']}")
    print("-"*60)

def view_all_bills():
    """查看全部账单（带分页功能）"""
    print("\n" + "-"*60)
    print("                    全部账单列表")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    # 使用分页展示
    paginate_bills(bills)

def query_by_date():
    """按日期模糊查询账单"""
    print("\n" + "-"*60)
    print("                  按日期模糊查询账单")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    print("\n  提示：支持模糊查询，例如输入 '2023' 可查询所有2023年的账单")
    print("  或输入 '05' 可查询所有5月份的账单")
    keyword = input("\n  请输入日期关键词：").strip()
    
    if not keyword:
        print_warning("查询关键词不能为空")
        return
    
    # 模糊搜索日期字段
    matched_bills = fuzzy_search(bills, keyword, ["日期"])
    
    if not matched_bills:
        print_info(f"没有找到包含关键词 '{keyword}' 的日期账单记录")
        return
    
    print_success(f"找到 {len(matched_bills)} 条匹配的账单记录")
    # 使用分页展示
    paginate_bills(matched_bills)

def query_by_type():
    """按收支类型查询账单（严格限定类型）"""
    print("\n" + "-"*60)
    print("                  按收支类型查询账单")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    # 严格限定类型选择
    while True:
        print("\n  请选择查询类型：")
        print("  [1] 收入")
        print("  [2] 支出")
        type_choice = input("  请选择（1-2）：").strip()
        
        if type_choice == "1":
            query_type = "收入"
            break
        elif type_choice == "2":
            query_type = "支出"
            break
        else:
            # 拦截任意自定义无效输入
            is_valid, error_msg = validate_bill_type(type_choice)
            if is_valid:
                query_type = type_choice
                break
            else:
                print_error("选择无效，仅可选 [1] 收入 或 [2] 支出")
    
    # 查找账单
    matched_bills = [bill for bill in bills if bill["收支类型"] == query_type]
    
    if not matched_bills:
        print_info(f"没有找到 {query_type} 类型的账单记录")
        return
    
    print_success(f"找到 {len(matched_bills)} 条 {query_type} 账单记录")
    # 使用分页展示
    paginate_bills(matched_bills)

def query_by_note():
    """按用途模糊查询账单"""
    print("\n" + "-"*60)
    print("                  按用途模糊查询账单")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    print("\n  提示：支持模糊查询，例如输入 '超市' 可查询所有包含'超市'的账单")
    keyword = input("\n  请输入用途关键词：").strip()
    
    if not keyword:
        print_warning("查询关键词不能为空")
        return
    
    # 模糊搜索用途备注字段
    matched_bills = fuzzy_search(bills, keyword, ["用途备注"])
    
    if not matched_bills:
        print_info(f"没有找到包含关键词 '{keyword}' 的用途账单记录")
        return
    
    print_success(f"找到 {len(matched_bills)} 条匹配的账单记录")
    # 使用分页展示
    paginate_bills(matched_bills)

def calculate_monthly_stats():
    """统计月度总收入与总支出"""
    print("\n" + "-"*60)
    print("                统计月度总收入与总支出")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    # 输入月份
    while True:
        month_input = input("\n  请输入月份（格式：YYYY-MM，按回车使用当前月）：").strip()
        is_valid, month_str, error_msg = validate_month(month_input)
        if is_valid:
            break
        print_error(error_msg)
    
    # 统计收入和支出
    total_income = 0.0
    total_expense = 0.0
    income_count = 0
    expense_count = 0
    
    for bill in bills:
        # 提取账单的年月部分
        bill_month = bill["日期"][:7]
        if bill_month == month_str:
            if bill["收支类型"] == "收入":
                total_income += bill["金额"]
                income_count += 1
            else:
                total_expense += bill["金额"]
                expense_count += 1
    
    # 打印结果
    print("\n" + "="*60)
    print(f"                  {month_str} 月度统计")
    print("="*60)
    print(f"  收入记录数:  {income_count} 条")
    print(f"  总收入:      ¥{total_income:.2f}")
    print("-"*60)
    print(f"  支出记录数:  {expense_count} 条")
    print(f"  总支出:      ¥{total_expense:.2f}")
    print("="*60)

def calculate_monthly_balance():
    """计算月度结余"""
    print("\n" + "-"*60)
    print("                    计算月度结余")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录")
        return
    
    # 输入月份
    while True:
        month_input = input("\n  请输入月份（格式：YYYY-MM，按回车使用当前月）：").strip()
        is_valid, month_str, error_msg = validate_month(month_input)
        if is_valid:
            break
        print_error(error_msg)
    
    # 统计收入和支出
    total_income = 0.0
    total_expense = 0.0
    income_count = 0
    expense_count = 0
    
    for bill in bills:
        # 提取账单的年月部分
        bill_month = bill["日期"][:7]
        if bill_month == month_str:
            if bill["收支类型"] == "收入":
                total_income += bill["金额"]
                income_count += 1
            else:
                total_expense += bill["金额"]
                expense_count += 1
    
    # 计算结余
    balance = total_income - total_expense
    
    # 打印结果
    print("\n" + "="*60)
    print(f"                  {month_str} 月度结余计算")
    print("="*60)
    print(f"  收入记录数:  {income_count} 条")
    print(f"  总收入:      ¥{total_income:.2f}")
    print("-"*60)
    print(f"  支出记录数:  {expense_count} 条")
    print(f"  总支出:      ¥{total_expense:.2f}")
    print("-"*60)
    print(f"  月度结余:    ¥{balance:.2f}")
    
    if balance > 0:
        print(f"  状态:        【盈余】本月节省了 ¥{balance:.2f}")
    elif balance < 0:
        print(f"  状态:        【赤字】本月超支了 ¥{abs(balance):.2f}")
    else:
        print("  状态:        【平衡】本月收支平衡")
    
    print("="*60)

def delete_bill():
    """删除指定账单记录（优化逻辑，明确反馈）"""
    print("\n" + "-"*60)
    print("                    删除指定账单记录")
    print("-"*60)
    
    if not bills:
        print_info("暂无账单记录可删除")
        return
    
    # 先显示所有账单
    print("\n  当前账单列表：")
    print("  " + "-"*90)
    print(f"  {'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
    print("  " + "-"*90)
    
    for bill in bills:
        print(f"  {bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
    
    print("  " + "-"*90)
    
    # 输入要删除的账单ID
    while True:
        id_input = input("\n  请输入要删除的账单ID（输入0取消）：").strip()
        
        if id_input == "0":
            print_info("已取消删除操作")
            return
        
        try:
            bill_id = int(id_input)
            
            # 查找账单
            bill_to_delete = None
            for bill in bills:
                if bill["id"] == bill_id:
                    bill_to_delete = bill
                    break
            
            if bill_to_delete:
                # 显示要删除的账单详情
                print("\n  将要删除以下账单：")
                print("  " + "-"*60)
                print(f"  账单ID:    {bill_to_delete['id']}")
                print(f"  日期:      {bill_to_delete['日期']}")
                print(f"  类型:      {bill_to_delete['收支类型']}")
                print(f"  金额:      ¥{bill_to_delete['金额']:.2f}")
                print(f"  备注:      {bill_to_delete['用途备注']}")
                print("  " + "-"*60)
                
                # 确认删除
                confirm = input("\n  确认删除？（y/n）：").strip().lower()
                if confirm == "y" or confirm == "yes":
                    bills.remove(bill_to_delete)
                    print_success(f"账单删除成功！已删除ID为 {bill_id} 的账单记录")
                else:
                    print_info("已取消删除操作")
                return
            else:
                print_error(f"没有找到ID为 {bill_id} 的账单记录，请重新输入")
        
        except ValueError:
            print_error("输入格式错误，请输入有效的数字ID")

def main():
    """主函数"""
    print("\n" + "="*60)
    print("        欢迎使用极简账单记账管理系统（增强版）")
    print("="*60)
    print_info("系统功能：支持模糊查询、分页展示、输入验证、异常处理")
    
    while True:
        choice = show_menu()
        
        try:
            if choice == "1":
                add_bill()
            elif choice == "2":
                view_all_bills()
            elif choice == "3":
                query_by_date()
            elif choice == "4":
                query_by_type()
            elif choice == "5":
                query_by_note()
            elif choice == "6":
                calculate_monthly_stats()
            elif choice == "7":
                calculate_monthly_balance()
            elif choice == "8":
                delete_bill()
            elif choice == "0":
                print("\n" + "="*60)
                print("      感谢使用极简账单记账管理系统，再见！")
                print("="*60)
                break
            else:
                print_error(f"输入无效 '{choice}'，请重新选择（0-8）")
        
        except Exception as e:
            # 全局异常捕获，防止程序崩溃
            print_error(f"操作异常：{str(e)}")
            print_warning("系统已恢复，请继续操作")

if __name__ == "__main__":
    main()
