#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生成绩管理系统
功能：学生信息录入、成绩添加、查看所有学生成绩、按总分/单科成绩排序、
      按姓名或学号查询成绩、删除学生信息、计算班级平均分与不及格人数统计
"""

import os
import sys

# 存储学生数据的字典，格式：{学号: {'name': 姓名, 'scores': {'语文': 分数, ...}}}
students = {}


def clear_screen():
    """清除屏幕"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    """打印标题"""
    print("=" * 60)
    print(f"{title:^60}")
    print("=" * 60)


def get_valid_input(prompt, input_type=str, allow_empty=False):
    """
    获取合法输入
    :param prompt: 提示信息
    :param input_type: 输入类型（str, int, float）
    :param allow_empty: 是否允许空输入
    :return: 转换后的输入值
    """
    while True:
        user_input = input(prompt).strip()
        
        if not allow_empty and not user_input:
            print("输入不能为空，请重新输入！")
            continue
        
        if allow_empty and not user_input:
            return None
        
        if input_type == int:
            try:
                return int(user_input)
            except ValueError:
                print("请输入有效的整数！")
                continue
        elif input_type == float:
            try:
                return float(user_input)
            except ValueError:
                print("请输入有效的数字！")
                continue
        else:
            return user_input


def get_valid_score(prompt, max_score=100):
    """
    获取合法的成绩（0-100之间的数字）
    :param prompt: 提示信息
    :param max_score: 满分值
    :return: 成绩
    """
    while True:
        score = get_valid_input(prompt, float, allow_empty=False)
        if 0 <= score <= max_score:
            return score
        else:
            print(f"成绩必须在0到{max_score}之间，请重新输入！")


def input_student_info():
    """录入学生信息"""
    print_header("学生信息录入")
    
    while True:
        student_id = get_valid_input("请输入学生学号：", str, allow_empty=False)
        
        if student_id in students:
            print("该学号已存在，请重新输入！")
            continue
        
        name = get_valid_input("请输入学生姓名：", str, allow_empty=False)
        
        students[student_id] = {
            'name': name,
            'scores': {}
        }
        
        print(f"学生 {name} (学号: {student_id}) 信息录入成功！")
        
        choice = get_valid_input("是否继续录入学生信息？(y/n): ", str, allow_empty=False)
        if choice.lower() != 'y':
            break
    
    input("\n按回车键返回主菜单...")


def add_scores():
    """添加成绩"""
    print_header("添加成绩")
    
    if not students:
        print("当前没有学生信息，请先录入学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    print("\n可选科目：语文、数学、英语、物理、化学、生物、历史、地理、政治")
    print("提示：可根据需要输入任意科目名称\n")
    
    while True:
        student_id = get_valid_input("请输入学生学号（输入'q'返回）：", str, allow_empty=False)
        
        if student_id.lower() == 'q':
            break
        
        if student_id not in students:
            print("该学号不存在，请重新输入！")
            continue
        
        student = students[student_id]
        print(f"\n当前学生：{student['name']} (学号: {student_id})")
        
        while True:
            subject = get_valid_input("请输入科目名称（输入'q'完成）：", str, allow_empty=False)
            
            if subject.lower() == 'q':
                break
            
            score = get_valid_score(f"请输入{subject}成绩：")
            
            students[student_id]['scores'][subject] = score
            print(f"{student['name']}的{subject}成绩 {score} 分已添加！")
        
        choice = get_valid_input("\n是否继续添加其他学生成绩？(y/n): ", str, allow_empty=False)
        if choice.lower() != 'y':
            break
    
    input("\n按回车键返回主菜单...")


def view_all_students():
    """查看所有学生成绩"""
    print_header("所有学生成绩信息")
    
    if not students:
        print("当前没有学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    all_subjects = set()
    for student in students.values():
        all_subjects.update(student['scores'].keys())
    
    all_subjects = sorted(all_subjects)
    
    header = ["学号", "姓名"]
    for subject in all_subjects:
        header.append(subject)
    header.extend(["总分", "平均分"])
    
    col_widths = [12, 10]
    for subject in all_subjects:
        col_widths.append(max(len(subject), 8))
    col_widths.extend([10, 10])
    
    print("-" * sum(col_widths))
    
    header_line = ""
    for i, item in enumerate(header):
        header_line += f"{item:^{col_widths[i]}}"
    print(header_line)
    
    print("-" * sum(col_widths))
    
    for student_id, student in students.items():
        name = student['name']
        scores = student['scores']
        
        total_score = sum(scores.values()) if scores else 0
        avg_score = total_score / len(scores) if scores else 0
        
        row = [student_id, name]
        
        for subject in all_subjects:
            row.append(f"{scores.get(subject, '-')}")
        
        row.append(f"{total_score:.1f}")
        row.append(f"{avg_score:.1f}")
        
        row_line = ""
        for i, item in enumerate(row):
            row_line += f"{item:^{col_widths[i]}}"
        print(row_line)
    
    print("-" * sum(col_widths))
    print(f"\n共 {len(students)} 名学生")
    
    input("\n按回车键返回主菜单...")


def sort_students():
    """按总分/单科成绩排序"""
    print_header("学生成绩排序")
    
    if not students:
        print("当前没有学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    print("\n排序方式：")
    print("1. 按总分排序")
    print("2. 按单科成绩排序")
    print("0. 返回主菜单")
    
    choice = get_valid_input("\n请选择排序方式（输入数字）：", int, allow_empty=False)
    
    if choice == 0:
        return
    elif choice == 1:
        sorted_list = sorted(
            students.items(),
            key=lambda x: sum(x[1]['scores'].values()) if x[1]['scores'] else 0,
            reverse=True
        )
        print("\n按总分从高到低排序：")
    elif choice == 2:
        all_subjects = set()
        for student in students.values():
            all_subjects.update(student['scores'].keys())
        
        if not all_subjects:
            print("当前没有成绩信息！")
            input("\n按回车键返回主菜单...")
            return
        
        print("\n可选科目：")
        for i, subject in enumerate(sorted(all_subjects), 1):
            print(f"{i}. {subject}")
        
        sub_choice = get_valid_input("\n请选择科目（输入数字）：", int, allow_empty=False)
        
        subjects_list = sorted(all_subjects)
        if 1 <= sub_choice <= len(subjects_list):
            selected_subject = subjects_list[sub_choice - 1]
            sorted_list = sorted(
                students.items(),
                key=lambda x: x[1]['scores'].get(selected_subject, -1),
                reverse=True
            )
            print(f"\n按{selected_subject}成绩从高到低排序：")
        else:
            print("无效的选择！")
            input("\n按回车键返回主菜单...")
            return
    else:
        print("无效的选择！")
        input("\n按回车键返回主菜单...")
        return
    
    all_subjects = set()
    for student in students.values():
        all_subjects.update(student['scores'].keys())
    all_subjects = sorted(all_subjects)
    
    header = ["排名", "学号", "姓名"]
    for subject in all_subjects:
        header.append(subject)
    header.extend(["总分", "平均分"])
    
    col_widths = [6, 12, 10]
    for subject in all_subjects:
        col_widths.append(max(len(subject), 8))
    col_widths.extend([10, 10])
    
    print("-" * sum(col_widths))
    
    header_line = ""
    for i, item in enumerate(header):
        header_line += f"{item:^{col_widths[i]}}"
    print(header_line)
    
    print("-" * sum(col_widths))
    
    for rank, (student_id, student) in enumerate(sorted_list, 1):
        name = student['name']
        scores = student['scores']
        
        total_score = sum(scores.values()) if scores else 0
        avg_score = total_score / len(scores) if scores else 0
        
        row = [str(rank), student_id, name]
        
        for subject in all_subjects:
            row.append(f"{scores.get(subject, '-')}")
        
        row.append(f"{total_score:.1f}")
        row.append(f"{avg_score:.1f}")
        
        row_line = ""
        for i, item in enumerate(row):
            row_line += f"{item:^{col_widths[i]}}"
        print(row_line)
    
    print("-" * sum(col_widths))
    
    input("\n按回车键返回主菜单...")


def search_student():
    """按姓名或学号查询成绩"""
    print_header("查询学生成绩")
    
    if not students:
        print("当前没有学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    print("\n查询方式：")
    print("1. 按学号查询")
    print("2. 按姓名查询")
    print("0. 返回主菜单")
    
    choice = get_valid_input("\n请选择查询方式（输入数字）：", int, allow_empty=False)
    
    if choice == 0:
        return
    elif choice == 1:
        student_id = get_valid_input("请输入学生学号：", str, allow_empty=False)
        
        if student_id in students:
            display_student_detail(student_id, students[student_id])
        else:
            print("未找到该学号的学生！")
    elif choice == 2:
        name = get_valid_input("请输入学生姓名：", str, allow_empty=False)
        
        found_students = []
        for student_id, student in students.items():
            if student['name'] == name:
                found_students.append((student_id, student))
        
        if found_students:
            print(f"\n找到 {len(found_students)} 名名为 '{name}' 的学生：")
            for student_id, student in found_students:
                display_student_detail(student_id, student)
        else:
            print(f"未找到名为 '{name}' 的学生！")
    else:
        print("无效的选择！")
    
    input("\n按回车键返回主菜单...")


def display_student_detail(student_id, student):
    """显示单个学生的详细信息"""
    name = student['name']
    scores = student['scores']
    
    total_score = sum(scores.values()) if scores else 0
    avg_score = total_score / len(scores) if scores else 0
    
    print("\n" + "-" * 40)
    print(f"学号: {student_id}")
    print(f"姓名: {name}")
    print("-" * 40)
    
    if scores:
        print("成绩信息：")
        for subject, score in scores.items():
            print(f"  {subject}: {score} 分")
        print("-" * 40)
        print(f"总分: {total_score:.1f} 分")
        print(f"平均分: {avg_score:.1f} 分")
    else:
        print("暂无成绩信息")
    
    print("-" * 40)


def delete_student():
    """删除学生信息"""
    print_header("删除学生信息")
    
    if not students:
        print("当前没有学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    student_id = get_valid_input("请输入要删除的学生学号（输入'q'取消）：", str, allow_empty=False)
    
    if student_id.lower() == 'q':
        print("已取消删除操作！")
        input("\n按回车键返回主菜单...")
        return
    
    if student_id in students:
        student = students[student_id]
        print(f"\n确认删除以下学生信息：")
        print(f"  学号: {student_id}")
        print(f"  姓名: {student['name']}")
        
        confirm = get_valid_input("\n确认删除？(y/n): ", str, allow_empty=False)
        
        if confirm.lower() == 'y':
            del students[student_id]
            print(f"学生 {student['name']} (学号: {student_id}) 信息已删除！")
        else:
            print("已取消删除操作！")
    else:
        print("未找到该学号的学生！")
    
    input("\n按回车键返回主菜单...")


def statistics():
    """计算班级平均分与不及格人数统计"""
    print_header("班级成绩统计")
    
    if not students:
        print("当前没有学生信息！")
        input("\n按回车键返回主菜单...")
        return
    
    all_subjects = set()
    for student in students.values():
        all_subjects.update(student['scores'].keys())
    
    if not all_subjects:
        print("当前没有成绩信息！")
        input("\n按回车键返回主菜单...")
        return
    
    all_subjects = sorted(all_subjects)
    
    print("-" * 60)
    print(f"{'科目':<10}{'平均分':<12}{'最高分':<12}{'最低分':<12}{'不及格人数':<12}")
    print("-" * 60)
    
    for subject in all_subjects:
        subject_scores = []
        for student in students.values():
            if subject in student['scores']:
                subject_scores.append(student['scores'][subject])
        
        if subject_scores:
            avg_score = sum(subject_scores) / len(subject_scores)
            max_score = max(subject_scores)
            min_score = min(subject_scores)
            fail_count = sum(1 for score in subject_scores if score < 60)
            fail_percent = (fail_count / len(subject_scores)) * 100
            
            print(f"{subject:<10}{avg_score:<12.1f}{max_score:<12.1f}{min_score:<12.1f}"
                  f"{fail_count:<6}({fail_percent:.1f}%)")
        else:
            print(f"{subject:<10}{'-':<12}{'-':<12}{'-':<12}{'-':<12}")
    
    print("-" * 60)
    
    total_scores = []
    for student in students.values():
        scores = student['scores']
        if scores:
            total_score = sum(scores.values())
            total_scores.append(total_score)
    
    if total_scores:
        avg_total = sum(total_scores) / len(total_scores)
        max_total = max(total_scores)
        min_total = min(total_scores)
        
        print(f"\n班级总成绩统计：")
        print(f"  平均总分: {avg_total:.1f} 分")
        print(f"  最高总分: {max_total:.1f} 分")
        print(f"  最低总分: {min_total:.1f} 分")
    
    print(f"\n班级总人数: {len(students)} 人")
    print(f"有成绩记录人数: {len([s for s in students.values() if s['scores']])} 人")
    
    input("\n按回车键返回主菜单...")


def main_menu():
    """主菜单"""
    while True:
        clear_screen()
        print_header("学生成绩管理系统")
        
        print("\n" + " " * 15 + "主 菜 单")
        print("=" * 60)
        print("  1. 学生信息录入")
        print("  2. 成绩添加")
        print("  3. 查看所有学生成绩")
        print("  4. 按总分/单科成绩排序")
        print("  5. 按姓名或学号查询成绩")
        print("  6. 删除学生信息")
        print("  7. 班级成绩统计")
        print("  0. 退出系统")
        print("=" * 60)
        print(f"\n当前共有 {len(students)} 名学生")
        
        choice = get_valid_input("\n请选择功能（输入数字）：", int, allow_empty=False)
        
        if choice == 0:
            print("\n感谢使用学生成绩管理系统，再见！")
            sys.exit(0)
        elif choice == 1:
            input_student_info()
        elif choice == 2:
            add_scores()
        elif choice == 3:
            view_all_students()
        elif choice == 4:
            sort_students()
        elif choice == 5:
            search_student()
        elif choice == 6:
            delete_student()
        elif choice == 7:
            statistics()
        else:
            print("\n无效的选择，请重新输入！")
            input("按回车键继续...")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n程序已被用户中断，再见！")
        sys.exit(0)
