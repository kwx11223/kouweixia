#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证模块
负责输入验证、格式检查和错误提示
"""

class InputValidator:
    """输入验证器类"""
    
    def __init__(self):
        """初始化验证器"""
        pass
    
    def get_non_empty_input(self, prompt, error_msg="输入不能为空，请重新输入！"):
        """
        获取非空输入
        :param prompt: 提示信息
        :param error_msg: 错误提示信息
        :return: 非空字符串
        """
        while True:
            user_input = input(prompt).strip()
            if user_input:
                return user_input
            print(error_msg)
    
    def get_valid_integer(self, prompt, min_val=None, max_val=None, 
                          error_msg="请输入有效的整数！", range_msg="输入超出范围！"):
        """
        获取合法的整数输入
        :param prompt: 提示信息
        :param min_val: 最小值（可选）
        :param max_val: 最大值（可选）
        :param error_msg: 类型错误提示
        :param range_msg: 范围错误提示
        :return: 合法的整数
        """
        while True:
            user_input = input(prompt).strip()
            
            if not user_input:
                print("输入不能为空，请重新输入！")
                continue
            
            try:
                value = int(user_input)
            except ValueError:
                print(error_msg)
                continue
            
            if min_val is not None and max_val is not None:
                if not (min_val <= value <= max_val):
                    print(f"{range_msg} 请输入 {min_val} 到 {max_val} 之间的整数。")
                    continue
            elif min_val is not None:
                if value < min_val:
                    print(f"{range_msg} 请输入大于等于 {min_val} 的整数。")
                    continue
            elif max_val is not None:
                if value > max_val:
                    print(f"{range_msg} 请输入小于等于 {max_val} 的整数。")
                    continue
            
            return value
    
    def get_valid_float(self, prompt, min_val=None, max_val=None, 
                       error_msg="请输入有效的数字！", range_msg="输入超出范围！"):
        """
        获取合法的浮点数输入
        :param prompt: 提示信息
        :param min_val: 最小值（可选）
        :param max_val: 最大值（可选）
        :param error_msg: 类型错误提示
        :param range_msg: 范围错误提示
        :return: 合法的浮点数
        """
        while True:
            user_input = input(prompt).strip()
            
            if not user_input:
                print("输入不能为空，请重新输入！")
                continue
            
            try:
                value = float(user_input)
            except ValueError:
                print(error_msg)
                continue
            
            if min_val is not None and max_val is not None:
                if not (min_val <= value <= max_val):
                    print(f"{range_msg} 请输入 {min_val} 到 {max_val} 之间的数字。")
                    continue
            elif min_val is not None:
                if value < min_val:
                    print(f"{range_msg} 请输入大于等于 {min_val} 的数字。")
                    continue
            elif max_val is not None:
                if value > max_val:
                    print(f"{range_msg} 请输入小于等于 {max_val} 的数字。")
                    continue
            
            return value
    
    def get_valid_score(self, prompt, min_score=0, max_score=100):
        """
        获取合法的成绩输入（0-100之间的数字）
        :param prompt: 提示信息
        :param min_score: 最低分，默认0
        :param max_score: 最高分，默认100
        :return: 合法的成绩
        """
        return self.get_valid_float(
            prompt,
            min_val=min_score,
            max_val=max_score,
            error_msg="成绩必须是数字，请重新输入！",
            range_msg=f"成绩必须在 {min_score} 到 {max_score} 之间"
        )
    
    def get_yes_no(self, prompt, default=None):
        """
        获取是/否输入
        :param prompt: 提示信息
        :param default: 默认值（'y' 或 'n'）
        :return: True表示是，False表示否
        """
        yes_values = ['y', 'yes', '是']
        no_values = ['n', 'no', '否']
        
        while True:
            user_input = input(prompt).strip().lower()
            
            if not user_input and default is not None:
                return default.lower() in yes_values
            
            if user_input in yes_values:
                return True
            elif user_input in no_values:
                return False
            else:
                print("请输入 'y' 或 'n'（或 '是' 或 '否'）！")
    
    def validate_student_id(self, student_id, data_manager):
        """
        验证学号是否唯一
        :param student_id: 学号
        :param data_manager: 数据管理器实例
        :return: (是否有效, 错误信息)
        """
        if not student_id:
            return False, "学号不能为空！"
        
        if data_manager.student_exists(student_id):
            return False, f"学号 '{student_id}' 已存在，不能重复添加！"
        
        return True, None
    
    def validate_name(self, name):
        """
        验证姓名格式
        :param name: 姓名
        :return: (是否有效, 错误信息)
        """
        if not name:
            return False, "姓名不能为空！"
        
        if len(name.strip()) == 0:
            return False, "姓名不能只包含空白字符！"
        
        return True, None
    
    def validate_subject(self, subject):
        """
        验证科目名称
        :param subject: 科目名称
        :return: (是否有效, 错误信息)
        """
        if not subject:
            return False, "科目名称不能为空！"
        
        if len(subject.strip()) == 0:
            return False, "科目名称不能只包含空白字符！"
        
        return True, None
