#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据管理模块
负责学生数据的存储、查询、更新和删除操作
"""

class DataManager:
    """数据管理器类"""
    
    def __init__(self):
        """初始化数据管理器"""
        self.students = {}
    
    def add_student(self, student_id, name):
        """
        添加学生信息
        :param student_id: 学号
        :param name: 姓名
        :return: True表示添加成功，False表示学号已存在
        """
        if student_id in self.students:
            return False
        
        self.students[student_id] = {
            'name': name,
            'scores': {}
        }
        return True
    
    def student_exists(self, student_id):
        """
        检查学号是否存在
        :param student_id: 学号
        :return: True表示存在，False表示不存在
        """
        return student_id in self.students
    
    def get_student(self, student_id):
        """
        获取学生信息
        :param student_id: 学号
        :return: 学生信息字典，如果不存在返回None
        """
        return self.students.get(student_id)
    
    def get_all_students(self):
        """
        获取所有学生信息
        :return: 学生字典的副本
        """
        return self.students.copy()
    
    def add_score(self, student_id, subject, score):
        """
        添加或更新学生成绩
        :param student_id: 学号
        :param subject: 科目名称
        :param score: 分数
        :return: True表示成功，False表示学生不存在
        """
        if student_id not in self.students:
            return False
        
        self.students[student_id]['scores'][subject] = score
        return True
    
    def get_scores(self, student_id):
        """
        获取学生成绩
        :param student_id: 学号
        :return: 成绩字典，如果学生不存在返回None
        """
        if student_id not in self.students:
            return None
        
        return self.students[student_id]['scores'].copy()
    
    def delete_student(self, student_id):
        """
        删除学生信息
        :param student_id: 学号
        :return: True表示删除成功，False表示学生不存在
        """
        if student_id not in self.students:
            return False
        
        del self.students[student_id]
        return True
    
    def get_students_count(self):
        """
        获取学生总数
        :return: 学生数量
        """
        return len(self.students)
    
    def get_all_subjects(self):
        """
        获取所有出现过的科目
        :return: 科目列表（已排序）
        """
        all_subjects = set()
        for student in self.students.values():
            all_subjects.update(student['scores'].keys())
        
        return sorted(all_subjects)
    
    def get_students_by_name(self, name):
        """
        按姓名查找学生
        :param name: 姓名
        :return: 匹配的学生列表 [(学号, 学生信息), ...]
        """
        result = []
        for student_id, student in self.students.items():
            if student['name'] == name:
                result.append((student_id, student.copy()))
        
        return result
    
    def get_total_score(self, student_id):
        """
        计算学生总分
        :param student_id: 学号
        :return: 总分，如果学生不存在返回None，如果没有成绩返回0
        """
        if student_id not in self.students:
            return None
        
        scores = self.students[student_id]['scores']
        return sum(scores.values()) if scores else 0
    
    def get_average_score(self, student_id):
        """
        计算学生平均分
        :param student_id: 学号
        :return: 平均分，如果学生不存在返回None，如果没有成绩返回0
        """
        if student_id not in self.students:
            return None
        
        scores = self.students[student_id]['scores']
        return sum(scores.values()) / len(scores) if scores else 0
    
    def get_subject_statistics(self, subject):
        """
        获取某科目的统计信息
        :param subject: 科目名称
        :return: 统计字典，包含平均分、最高分、最低分、不及格人数
        """
        scores = []
        for student in self.students.values():
            if subject in student['scores']:
                scores.append(student['scores'][subject])
        
        if not scores:
            return None
        
        return {
            'avg': sum(scores) / len(scores),
            'max': max(scores),
            'min': min(scores),
            'fail_count': sum(1 for s in scores if s < 60),
            'total_count': len(scores)
        }
    
    def sort_by_total_score(self, reverse=True):
        """
        按总分排序
        :param reverse: True表示降序，False表示升序
        :return: 排序后的学生列表 [(学号, 学生信息), ...]
        """
        return sorted(
            self.students.items(),
            key=lambda x: sum(x[1]['scores'].values()) if x[1]['scores'] else 0,
            reverse=reverse
        )
    
    def sort_by_subject(self, subject, reverse=True):
        """
        按指定科目成绩排序
        :param subject: 科目名称
        :param reverse: True表示降序，False表示升序
        :return: 排序后的学生列表 [(学号, 学生信息), ...]
        """
        return sorted(
            self.students.items(),
            key=lambda x: x[1]['scores'].get(subject, -1),
            reverse=reverse
        )
