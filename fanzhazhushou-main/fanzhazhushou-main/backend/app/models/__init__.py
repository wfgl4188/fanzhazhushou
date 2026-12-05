"""SQLAlchemy ORM mappings for the anti_fraud database."""

from app.models.ai import AiCallLog, AiDetectionTask, AiModel
from app.models.alert import AlertRecord
from app.models.ai_knowledge import AiKnowledgeBase, AiKnowledgeDoc, AiPromptTemplate
from app.models.content import CmsCategory, CmsContent, CmsCourse, CmsCourseChapter, CmsQuiz
from app.models.detection import DetAnalysisStep, DetMedia, DetRecord
from app.models.fraud import FraudDevice, FraudMessage
from app.models.guardian import GuardianAlert, GuardianRelation, ReportRecord, RiskRule
from app.models.learning import LearnUserProgress, LearnUserQuizRecord
from app.models.sys_config import SysConfig, SysNotificationTemplate
from app.models.system import SysAdminUser, SysOperationLog, SysRolePermission
from app.models.user import SysUser, SysUserLoginLog, SysUserProfile, SysUserSecurityScore
from app.models.user_tags import UserTag, UserTagRelation

__all__ = [
    "AiCallLog",
    "AiDetectionTask",
    "AiKnowledgeBase",
    "AiKnowledgeDoc",
    "AiModel",
    "AiPromptTemplate",
    "AlertRecord",
    "CmsCategory",
    "CmsContent",
    "CmsCourse",
    "CmsCourseChapter",
    "CmsQuiz",
    "DetAnalysisStep",
    "DetMedia",
    "DetRecord",
    "FraudDevice",
    "FraudMessage",
    "GuardianAlert",
    "GuardianRelation",
    "LearnUserProgress",
    "LearnUserQuizRecord",
    "ReportRecord",
    "RiskRule",
    "SysAdminUser",
    "SysConfig",
    "SysNotificationTemplate",
    "SysOperationLog",
    "SysUser",
    "SysUserLoginLog",
    "SysUserProfile",
    "SysUserSecurityScore",
    "UserTag",
    "UserTagRelation",
]
