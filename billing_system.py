# -*- coding: utf-8 -*-
"""
极简账单记账管理系统
"""

import datetime

# 存储账单数据的列表，每个账单是一个字典
bills = []

def show_menu():
    """显示主菜单"""
    print("\n" + "="*50)
    print("            极简账单记账管理系统")
    print("="*50)
    print("1. 添加收支账单")
    print("2. 查看全部账单")
    print("3. 按日期查询账单")
    print("4. 按收支类型查询账单")
    print("5. 统计月度总收入与总支出")
    print("6. 计算月度结余")
    print("7. 删除指定账单记录")
    print("0. 退出系统")
    print("="*50)
    return input("请选择操作（0-7）：")

def add_bill():
    """添加收支账单"""
    print("\n--- 添加收支账单 ---")
    
    # 输入日期
    date_str = input("请输入日期（格式：YYYY-MM-DD，按回车使用今天）：")
    if not date_str:
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    else:
        # 验证日期格式
        try:
            datetime.datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print("日期格式错误，请使用 YYYY-MM-DD 格式")
            return
    
    # 输入收支类型
    while True:
        bill_type = input("请输入收支类型（收入/支出）：").strip()
        if bill_type in ["收入", "支出"]:
            break
        print("输入错误，请输入'收入'或'支出'")
    
    # 输入金额
    while True:
        amount_str = input("请输入金额：").strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                print("金额必须大于0，请重新输入")
                continue
            break
        except ValueError:
            print("金额格式错误，请输入数字")
    
    # 输入用途备注
    note = input("请输入用途备注：").strip()
    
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
    print("\n✅ 账单添加成功！")
    print(f"账单ID: {bill['id']}")
    print(f"日期: {bill['日期']}")
    print(f"类型: {bill['收支类型']}")
    print(f"金额: ¥{bill['金额']:.2f}")
    print(f"备注: {bill['用途备注']}")

def view_all_bills():
    """查看全部账单"""
    print("\n--- 全部账单列表 ---")
    
    if not bills:
        print("暂无账单记录")
        return
    
    # 打印表头
    print("\n" + "-"*90)
    print(f"{'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
    print("-"*90)
    
    # 打印账单
    for bill in bills:
        print(f"{bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
    
    print("-"*90)
    print(f"共 {len(bills)} 条账单记录")

def query_by_date():
    """按日期查询账单"""
    print("\n--- 按日期查询账单 ---")
    
    if not bills:
        print("暂无账单记录")
        return
    
    query_date = input("请输入查询日期（格式：YYYY-MM-DD）：").strip()
    
    # 验证日期格式
    try:
        datetime.datetime.strptime(query_date, "%Y-%m-%d")
    except ValueError:
        print("日期格式错误，请使用 YYYY-MM-DD 格式")
        return
    
    # 查找账单
    matched_bills = [bill for bill in bills if bill["日期"] == query_date]
    
    if not matched_bills:
        print(f"没有找到 {query_date} 的账单记录")
        return
    
    # 打印结果
    print("\n" + "-"*90)
    print(f"{'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
    print("-"*90)
    
    for bill in matched_bills:
        print(f"{bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
    
    print("-"*90)
    print(f"共找到 {len(matched_bills)} 条账单记录")

def query_by_type():
    """按收支类型查询账单"""
    print("\n--- 按收支类型查询账单 ---")
    
    if not bills:
        print("暂无账单记录")
        return
    
    while True:
        query_type = input("请输入查询类型（收入/支出）：").strip()
        if query_type in ["收入", "支出"]:
            break
        print("输入错误，请输入'收入'或'支出'")
    
    # 查找账单
    matched_bills = [bill for bill in bills if bill["收支类型"] == query_type]
    
    if not matched_bills:
        print(f"没有找到 {query_type} 类型的账单记录")
        return
    
    # 打印结果
    print("\n" + "-"*90)
    print(f"{'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
    print("-"*90)
    
    for bill in matched_bills:
        print(f"{bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
    
    print("-"*90)
    print(f"共找到 {len(matched_bills)} 条账单记录")

def calculate_monthly_stats():
    """统计月度总收入与总支出"""
    print("\n--- 统计月度总收入与总支出 ---")
    
    if not bills:
        print("暂无账单记录")
        return
    
    # 输入月份
    month_str = input("请输入月份（格式：YYYY-MM，按回车使用当前月）：").strip()
    if not month_str:
        month_str = datetime.datetime.now().strftime("%Y-%m")
    else:
        # 验证月份格式
        try:
            datetime.datetime.strptime(month_str, "%Y-%m")
        except ValueError:
            print("月份格式错误，请使用 YYYY-MM 格式")
            return
    
    # 统计收入和支出
    total_income = 0.0
    total_expense = 0.0
    
    for bill in bills:
        # 提取账单的年月部分
        bill_month = bill["日期"][:7]
        if bill_month == month_str:
            if bill["收支类型"] == "收入":
                total_income += bill["金额"]
            else:
                total_expense += bill["金额"]
    
    # 打印结果
    print("\n" + "="*50)
    print(f"         {month_str} 月度统计")
    print("="*50)
    print(f"总收入: ¥{total_income:.2f}")
    print(f"总支出: ¥{total_expense:.2f}")
    print("="*50)

def calculate_monthly_balance():
    """计算月度结余"""
    print("\n--- 计算月度结余 ---")
    
    if not bills:
        print("暂无账单记录")
        return
    
    # 输入月份
    month_str = input("请输入月份（格式：YYYY-MM，按回车使用当前月）：").strip()
    if not month_str:
        month_str = datetime.datetime.now().strftime("%Y-%m")
    else:
        # 验证月份格式
        try:
            datetime.datetime.strptime(month_str, "%Y-%m")
        except ValueError:
            print("月份格式错误，请使用 YYYY-MM 格式")
            return
    
    # 统计收入和支出
    total_income = 0.0
    total_expense = 0.0
    
    for bill in bills:
        # 提取账单的年月部分
        bill_month = bill["日期"][:7]
        if bill_month == month_str:
            if bill["收支类型"] == "收入":
                total_income += bill["金额"]
            else:
                total_expense += bill["金额"]
    
    # 计算结余
    balance = total_income - total_expense
    
    # 打印结果
    print("\n" + "="*60)
    print(f"              {month_str} 月度结余计算")
    print("="*60)
    print(f"总收入:    ¥{total_income:.2f}")
    print(f"总支出:    ¥{total_expense:.2f}")
    print("-"*60)
    print(f"月度结余:  ¥{balance:.2f}")
    
    if balance > 0:
        print(f"状态:      盈余（本月节省了 ¥{balance:.2f}）")
    elif balance < 0:
        print(f"状态:      赤字（本月超支了 ¥{abs(balance):.2f}）")
    else:
        print("状态:      收支平衡")
    
    print("="*60)

def delete_bill():
    """删除指定账单记录"""
    print("\n--- 删除指定账单记录 ---")
    
    if not bills:
        print("暂无账单记录可删除")
        return
    
    # 先显示所有账单
    print("\n当前账单列表：")
    print("-"*90)
    print(f"{'ID':<5} {'日期':<12} {'类型':<8} {'金额':<12} {'备注':<40}")
    print("-"*90)
    
    for bill in bills:
        print(f"{bill['id']:<5} {bill['日期']:<12} {bill['收支类型']:<8} ¥{bill['金额']:<10.2f} {bill['用途备注']:<40}")
    
    print("-"*90)
    
    # 输入要删除的账单ID
    while True:
        id_str = input("\n请输入要删除的账单ID（输入0取消）：").strip()
        try:
            bill_id = int(id_str)
            if bill_id == 0:
                print("已取消删除操作")
                return
            
            # 查找账单
            bill_to_delete = None
            for bill in bills:
                if bill["id"] == bill_id:
                    bill_to_delete = bill
                    break
            
            if bill_to_delete:
                # 确认删除
                print("\n将要删除以下账单：")
                print(f"ID: {bill_to_delete['id']}")
                print(f"日期: {bill_to_delete['日期']}")
                print(f"类型: {bill_to_delete['收支类型']}")
                print(f"金额: ¥{bill_to_delete['金额']:.2f}")
                print(f"备注: {bill_to_delete['用途备注']}")
                
                confirm = input("\n确认删除？（y/n）：").strip().lower()
                if confirm == "y":
                    bills.remove(bill_to_delete)
                    print("\n✅ 账单删除成功！")
                else:
                    print("已取消删除操作")
                break
            else:
                print(f"没有找到ID为 {bill_id} 的账单，请重新输入")
        
        except ValueError:
            print("输入错误，请输入有效的数字ID")

def main():
    """主函数"""
    print("\n欢迎使用极简账单记账管理系统！")
    
    while True:
        choice = show_menu()
        
        if choice == "1":
            add_bill()
        elif choice == "2":
            view_all_bills()
        elif choice == "3":
            query_by_date()
        elif choice == "4":
            query_by_type()
        elif choice == "5":
            calculate_monthly_stats()
        elif choice == "6":
            calculate_monthly_balance()
        elif choice == "7":
            delete_bill()
        elif choice == "0":
            print("\n感谢使用极简账单记账管理系统，再见！")
            break
        else:
            print("\n❌ 输入无效，请重新选择（0-7）")

if __name__ == "__main__":
    main()
