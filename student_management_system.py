#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生成绩管理系统
功能：学生信息录入、成绩添加、查看所有学生成绩、按总分/单科成绩排序、
      按姓名或学号查询成绩、删除学生信息、计算班级平均分与不及格人数统计

使用模块化设计：
- data_manager.py: 数据管理模块
- validators.py: 输入验证模块
"""

import os
import sys

from data_manager import DataManager
from validators import InputValidator


class StudentManagementSystem:
    """学生成绩管理系统主类"""
    
    def __init__(self):
        """初始化系统"""
        self.data_manager = DataManager()
        self.validator = InputValidator()
    
    def clear_screen(self):
        """清除屏幕"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self, title):
        """打印标题"""
        print("=" * 60)
        print(f"{title:^60}")
        print("=" * 60)
    
    def input_student_info(self):
        """录入学生信息"""
        self.print_header("学生信息录入")
        
        while True:
            print("\n请输入学生信息（输入 'q' 退出录入）：")
            
            while True:
                student_id = self.validator.get_non_empty_input(
                    "请输入学生学号：",
                    "学号不能为空，请重新输入！"
                )
                
                if student_id.lower() == 'q':
                    print("已退出录入模式。")
                    input("\n按回车键返回主菜单...")
                    return
                
                is_valid, error_msg = self.validator.validate_student_id(
                    student_id, 
                    self.data_manager
                )
                
                if is_valid:
                    break
                else:
                    print(f"错误：{error_msg}")
            
            while True:
                name = self.validator.get_non_empty_input(
                    "请输入学生姓名：",
                    "姓名不能为空，请重新输入！"
                )
                
                is_valid, error_msg = self.validator.validate_name(name)
                
                if is_valid:
                    break
                else:
                    print(f"错误：{error_msg}")
            
            success = self.data_manager.add_student(student_id, name)
            
            if success:
                print(f"\n✓ 学生 {name} (学号: {student_id}) 信息录入成功！")
            else:
                print(f"\n✗ 录入失败，学号 {student_id} 已存在！")
            
            print("-" * 60)
            continue_add = self.validator.get_yes_no("是否继续录入学生信息？(y/n): ")
            
            if not continue_add:
                break
        
        input("\n按回车键返回主菜单...")
    
    def add_scores(self):
        """添加成绩"""
        self.print_header("添加成绩")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息，请先录入学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        print("\n提示：")
        print("  - 可输入任意科目名称（语文、数学、英语等）")
        print("  - 成绩必须在 0-100 之间")
        print("  - 输入 'q' 可退出当前操作\n")
        
        while True:
            student_id = self.validator.get_non_empty_input(
                "请输入学生学号（输入 'q' 返回）：",
                "学号不能为空，请重新输入！"
            )
            
            if student_id.lower() == 'q':
                break
            
            if not self.data_manager.student_exists(student_id):
                print(f"错误：学号 '{student_id}' 不存在，请重新输入！")
                continue
            
            student = self.data_manager.get_student(student_id)
            print(f"\n当前学生：{student['name']} (学号: {student_id})")
            
            existing_scores = self.data_manager.get_scores(student_id)
            if existing_scores:
                print("已有成绩：")
                for subject, score in existing_scores.items():
                    print(f"  {subject}: {score} 分")
            else:
                print("该学生暂无成绩记录。")
            
            print("\n开始添加成绩：")
            
            while True:
                while True:
                    subject = self.validator.get_non_empty_input(
                        "\n请输入科目名称（输入 'q' 完成当前学生）：",
                        "科目名称不能为空，请重新输入！"
                    )
                    
                    if subject.lower() == 'q':
                        break
                    
                    is_valid, error_msg = self.validator.validate_subject(subject)
                    if is_valid:
                        break
                    else:
                        print(f"错误：{error_msg}")
                
                if subject.lower() == 'q':
                    break
                
                score = self.validator.get_valid_score(
                    f"请输入 {subject} 成绩（0-100）：",
                    min_score=0,
                    max_score=100
                )
                
                success = self.data_manager.add_score(student_id, subject, score)
                
                if success:
                    student_name = self.data_manager.get_student(student_id)['name']
                    print(f"\n✓ {student_name} 的 {subject} 成绩 {score} 分已添加！")
                else:
                    print(f"\n✗ 添加失败！")
            
            print("-" * 60)
            continue_add = self.validator.get_yes_no("是否继续添加其他学生成绩？(y/n): ")
            
            if not continue_add:
                break
        
        input("\n按回车键返回主菜单...")
    
    def view_all_students(self):
        """查看所有学生成绩"""
        self.print_header("所有学生成绩信息")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        all_subjects = self.data_manager.get_all_subjects()
        all_students = self.data_manager.get_all_students()
        
        header = ["学号", "姓名"]
        for subject in all_subjects:
            header.append(subject)
        header.extend(["总分", "平均分"])
        
        col_widths = [12, 10]
        for subject in all_subjects:
            col_widths.append(max(len(subject), 8))
        col_widths.extend([10, 10])
        
        total_width = sum(col_widths)
        
        print("-" * total_width)
        
        header_line = ""
        for i, item in enumerate(header):
            header_line += f"{item:^{col_widths[i]}}"
        print(header_line)
        
        print("-" * total_width)
        
        for student_id, student in all_students.items():
            name = student['name']
            scores = student['scores']
            
            total_score = self.data_manager.get_total_score(student_id)
            avg_score = self.data_manager.get_average_score(student_id)
            
            row = [student_id, name]
            
            for subject in all_subjects:
                row.append(f"{scores.get(subject, '-')}")
            
            row.append(f"{total_score:.1f}")
            row.append(f"{avg_score:.1f}")
            
            row_line = ""
            for i, item in enumerate(row):
                row_line += f"{item:^{col_widths[i]}}"
            print(row_line)
        
        print("-" * total_width)
        print(f"\n共 {self.data_manager.get_students_count()} 名学生")
        
        input("\n按回车键返回主菜单...")
    
    def sort_students(self):
        """按总分/单科成绩排序"""
        self.print_header("学生成绩排序")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        print("\n排序方式：")
        print("  1. 按总分排序（从高到低）")
        print("  2. 按单科成绩排序（从高到低）")
        print("  0. 返回主菜单")
        
        choice = self.validator.get_valid_integer(
            "\n请选择排序方式（输入数字）：",
            min_val=0,
            max_val=2,
            error_msg="请输入有效的数字选项！",
            range_msg="选项超出范围"
        )
        
        if choice == 0:
            return
        elif choice == 1:
            sorted_list = self.data_manager.sort_by_total_score(reverse=True)
            print("\n✓ 按总分从高到低排序：")
        elif choice == 2:
            all_subjects = self.data_manager.get_all_subjects()
            
            if not all_subjects:
                print("\n当前没有成绩信息，无法按单科排序！")
                input("\n按回车键返回主菜单...")
                return
            
            print("\n可选科目：")
            for i, subject in enumerate(all_subjects, 1):
                print(f"  {i}. {subject}")
            
            sub_choice = self.validator.get_valid_integer(
                "\n请选择科目（输入数字）：",
                min_val=1,
                max_val=len(all_subjects),
                error_msg="请输入有效的数字选项！",
                range_msg="选项超出范围"
            )
            
            selected_subject = all_subjects[sub_choice - 1]
            sorted_list = self.data_manager.sort_by_subject(selected_subject, reverse=True)
            print(f"\n✓ 按 {selected_subject} 成绩从高到低排序：")
        
        all_subjects = self.data_manager.get_all_subjects()
        
        header = ["排名", "学号", "姓名"]
        for subject in all_subjects:
            header.append(subject)
        header.extend(["总分", "平均分"])
        
        col_widths = [6, 12, 10]
        for subject in all_subjects:
            col_widths.append(max(len(subject), 8))
        col_widths.extend([10, 10])
        
        total_width = sum(col_widths)
        
        print("-" * total_width)
        
        header_line = ""
        for i, item in enumerate(header):
            header_line += f"{item:^{col_widths[i]}}"
        print(header_line)
        
        print("-" * total_width)
        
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
        
        print("-" * total_width)
        
        input("\n按回车键返回主菜单...")
    
    def search_student(self):
        """按姓名或学号查询成绩"""
        self.print_header("查询学生成绩")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        print("\n查询方式：")
        print("  1. 按学号查询")
        print("  2. 按姓名查询")
        print("  0. 返回主菜单")
        
        choice = self.validator.get_valid_integer(
            "\n请选择查询方式（输入数字）：",
            min_val=0,
            max_val=2,
            error_msg="请输入有效的数字选项！",
            range_msg="选项超出范围"
        )
        
        if choice == 0:
            return
        elif choice == 1:
            student_id = self.validator.get_non_empty_input(
                "请输入学生学号：",
                "学号不能为空，请重新输入！"
            )
            
            if self.data_manager.student_exists(student_id):
                student = self.data_manager.get_student(student_id)
                self.display_student_detail(student_id, student)
            else:
                print(f"\n✗ 未找到学号为 '{student_id}' 的学生！")
        elif choice == 2:
            name = self.validator.get_non_empty_input(
                "请输入学生姓名：",
                "姓名不能为空，请重新输入！"
            )
            
            found_students = self.data_manager.get_students_by_name(name)
            
            if found_students:
                print(f"\n✓ 找到 {len(found_students)} 名名为 '{name}' 的学生：")
                for student_id, student in found_students:
                    self.display_student_detail(student_id, student)
            else:
                print(f"\n✗ 未找到名为 '{name}' 的学生！")
        
        input("\n按回车键返回主菜单...")
    
    def display_student_detail(self, student_id, student):
        """显示单个学生的详细信息"""
        name = student['name']
        scores = student['scores']
        
        total_score = sum(scores.values()) if scores else 0
        avg_score = total_score / len(scores) if scores else 0
        
        print("\n" + "-" * 40)
        print(f"  学号: {student_id}")
        print(f"  姓名: {name}")
        print("-" * 40)
        
        if scores:
            print("  成绩信息：")
            for subject, score in scores.items():
                status = "及格" if score >= 60 else "不及格"
                print(f"    {subject}: {score} 分 ({status})")
            print("-" * 40)
            print(f"  总分: {total_score:.1f} 分")
            print(f"  平均分: {avg_score:.1f} 分")
        else:
            print("  暂无成绩信息")
        
        print("-" * 40)
    
    def delete_student(self):
        """删除学生信息"""
        self.print_header("删除学生信息")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        student_id = self.validator.get_non_empty_input(
            "\n请输入要删除的学生学号（输入 'q' 取消）：",
            "学号不能为空，请重新输入！"
        )
        
        if student_id.lower() == 'q':
            print("已取消删除操作！")
            input("\n按回车键返回主菜单...")
            return
        
        if self.data_manager.student_exists(student_id):
            student = self.data_manager.get_student(student_id)
            print(f"\n确认删除以下学生信息：")
            print(f"  学号: {student_id}")
            print(f"  姓名: {student['name']}")
            
            if student['scores']:
                print(f"  已录入 {len(student['scores'])} 科成绩")
            
            confirm = self.validator.get_yes_no("\n确认删除此学生信息？(y/n): ")
            
            if confirm:
                success = self.data_manager.delete_student(student_id)
                if success:
                    print(f"\n✓ 学生 {student['name']} (学号: {student_id}) 信息已删除！")
                else:
                    print("\n✗ 删除失败！")
            else:
                print("\n已取消删除操作！")
        else:
            print(f"\n✗ 未找到学号为 '{student_id}' 的学生！")
        
        input("\n按回车键返回主菜单...")
    
    def statistics(self):
        """计算班级平均分与不及格人数统计"""
        self.print_header("班级成绩统计")
        
        if self.data_manager.get_students_count() == 0:
            print("\n当前没有学生信息！")
            input("\n按回车键返回主菜单...")
            return
        
        all_subjects = self.data_manager.get_all_subjects()
        
        if not all_subjects:
            print("\n当前没有成绩信息！")
            input("\n按回车键返回主菜单...")
            return
        
        print("-" * 70)
        print(f"{'科目':<10}{'平均分':<12}{'最高分':<12}{'最低分':<12}{'不及格人数':<15}")
        print("-" * 70)
        
        for subject in all_subjects:
            stats = self.data_manager.get_subject_statistics(subject)
            
            if stats:
                fail_percent = (stats['fail_count'] / stats['total_count']) * 100
                print(f"{subject:<10}{stats['avg']:<12.1f}{stats['max']:<12.1f}"
                      f"{stats['min']:<12.1f}{stats['fail_count']:<6}({fail_percent:.1f}%)")
            else:
                print(f"{subject:<10}{'-':<12}{'-':<12}{'-':<12}{'-':<15}")
        
        print("-" * 70)
        
        total_scores = []
        students_with_scores = 0
        
        all_students = self.data_manager.get_all_students()
        for student in all_students.values():
            scores = student['scores']
            if scores:
                total_score = sum(scores.values())
                total_scores.append(total_score)
                students_with_scores += 1
        
        if total_scores:
            avg_total = sum(total_scores) / len(total_scores)
            max_total = max(total_scores)
            min_total = min(total_scores)
            
            print(f"\n班级总成绩统计：")
            print(f"  平均总分: {avg_total:.1f} 分")
            print(f"  最高总分: {max_total:.1f} 分")
            print(f"  最低总分: {min_total:.1f} 分")
        
        print(f"\n班级总人数: {self.data_manager.get_students_count()} 人")
        print(f"有成绩记录人数: {students_with_scores} 人")
        
        input("\n按回车键返回主菜单...")
    
    def main_menu(self):
        """主菜单"""
        while True:
            self.clear_screen()
            self.print_header("学生成绩管理系统")
            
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
            print(f"\n当前共有 {self.data_manager.get_students_count()} 名学生")
            
            choice = self.validator.get_valid_integer(
                "\n请选择功能（输入数字）：",
                min_val=0,
                max_val=7,
                error_msg="请输入有效的数字选项！",
                range_msg="选项超出范围"
            )
            
            if choice == 0:
                print("\n感谢使用学生成绩管理系统，再见！")
                sys.exit(0)
            elif choice == 1:
                self.input_student_info()
            elif choice == 2:
                self.add_scores()
            elif choice == 3:
                self.view_all_students()
            elif choice == 4:
                self.sort_students()
            elif choice == 5:
                self.search_student()
            elif choice == 6:
                self.delete_student()
            elif choice == 7:
                self.statistics()


def main():
    """主函数"""
    try:
        system = StudentManagementSystem()
        system.main_menu()
    except KeyboardInterrupt:
        print("\n\n程序已被用户中断，再见！")
        sys.exit(0)


if __name__ == "__main__":
    main()
