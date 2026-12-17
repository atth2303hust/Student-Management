"""Giao diện người dùng Tkinter và tiện ích dùng chung."""
from .AccountPanel import AccountPanel
from .CatalogPanel import CatalogPanel
from .DashboardFrame import DashboardFrame
from .EnrollmentPanel import EnrollmentPanel
from .GradePanel import GradePanel
from .LoginFrame import LoginFrame
from .NotificationPanel import NotificationPanel
from .RegisterDialog import RegisterDialog
from .ReportPanel import ReportPanel
from .SectionPanel import SectionPanel
from .StudentPanel import StudentPanel
from .StyleUtil import FormModal, KhungCoBan, dong_dang_chon, tao_bang, tao_nhan
from .TranscriptPanel import TranscriptPanel

__all__ = [
    "DashboardFrame",
    "LoginFrame",
    "RegisterDialog",
    "StudentPanel",
    "SectionPanel",
    "EnrollmentPanel",
    "TranscriptPanel",
    "NotificationPanel",
    "GradePanel",
    "CatalogPanel",
    "ReportPanel",
    "AccountPanel",
    "FormModal",
    "KhungCoBan",
    "tao_nhan",
    "tao_bang",
    "dong_dang_chon",
]
