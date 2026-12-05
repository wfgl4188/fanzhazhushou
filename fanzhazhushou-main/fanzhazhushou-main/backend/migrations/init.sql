-- ============================================================
-- AI反诈助手 — 数据库初始化脚本 (MySQL 8.0+)
-- 执行方式: mysql -u root -p < backend/migrations/init.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS anti_fraud
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE anti_fraud;

-- ============================================================
-- 1. 小程序用户表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_users (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    openid          VARCHAR(64)     NULL     COMMENT '微信OpenID',
    unionid         VARCHAR(64)     NULL     COMMENT '微信UnionID',
    nickname        VARCHAR(64)     NOT NULL DEFAULT '' COMMENT '昵称',
    avatar_url      VARCHAR(512)    NULL     COMMENT '头像URL',
    phone           VARCHAR(20)     NULL     COMMENT '手机号',
    email           VARCHAR(128)    NULL     COMMENT '邮箱',
    password_hash   VARCHAR(256)    NULL     COMMENT '密码哈希(非微信登录)',
    role            ENUM('normal','elder','guardian') NOT NULL DEFAULT 'normal' COMMENT '用户角色',
    risk_level      ENUM('high','medium','low','none') NOT NULL DEFAULT 'none' COMMENT '综合风险等级',
    total_detections INT UNSIGNED   NOT NULL DEFAULT 0 COMMENT '累计检测次数',
    status          ENUM('active','restricted') NOT NULL DEFAULT 'active' COMMENT '账号状态',
    last_active_at  DATETIME        NULL     COMMENT '最后活跃时间',
    registered_at   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted_at      DATETIME        NULL     COMMENT '软删除标记',
    extension       JSON            NULL     COMMENT '扩展字段(订阅消息额度池 sub_msg_quota 等)',
    UNIQUE INDEX uk_openid (openid),
    INDEX idx_phone (phone),
    INDEX idx_role (role),
    INDEX idx_risk_level (risk_level),
    INDEX idx_status (status),
    INDEX idx_deleted_at (deleted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='小程序用户表';

-- ============================================================
-- 2. 管理员表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_admin_users (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '管理员ID',
    username        VARCHAR(64)     NOT NULL COMMENT '登录用户名',
    nickname        VARCHAR(64)     NOT NULL DEFAULT '' COMMENT '显示昵称',
    avatar_url      VARCHAR(512)    NULL     COMMENT '头像',
    password_hash   VARCHAR(256)    NOT NULL COMMENT '密码哈希',
    role            ENUM('super_admin','admin','operator','viewer') NOT NULL DEFAULT 'viewer' COMMENT '管理员角色',
    status          ENUM('active','disabled') NOT NULL DEFAULT 'active' COMMENT '账号状态',
    last_login_at   DATETIME        NULL     COMMENT '最后登录时间',
    last_login_ip   VARCHAR(45)     NULL     COMMENT '最后登录IP',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX uk_username (username),
    INDEX idx_role (role),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='管理员表';

-- ============================================================
-- 3. 用户扩展信息表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_user_profiles (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    user_id             BIGINT UNSIGNED NOT NULL COMMENT 'FK->sys_users.id',
    real_name           VARCHAR(32)     NULL     COMMENT '真实姓名',
    id_card             VARCHAR(128)    NULL     COMMENT '身份证号(加密)',
    gender              ENUM('male','female','unknown') NOT NULL DEFAULT 'unknown' COMMENT '性别',
    birthday            DATE            NULL     COMMENT '生日',
    region              VARCHAR(128)    NULL     COMMENT '所在地区',
    emergency_contact   VARCHAR(20)     NULL     COMMENT '紧急联系人电话',
    emergency_relation  VARCHAR(32)     NULL     COMMENT '紧急联系人关系',
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX uk_user_id (user_id),
    CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES sys_users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户扩展信息表';

-- ============================================================
-- 4. 用户安全评分表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_user_security_scores (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    user_id         BIGINT UNSIGNED NOT NULL COMMENT 'FK->sys_users.id',
    total_score     DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '综合安全分(0-100)',
    awareness_score DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '防骗意识维度',
    behavior_score  DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '行为安全维度',
    device_score    DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '设备安全维度',
    social_score    DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '社交安全维度',
    evaluated_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评估时间',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_evaluated_at (evaluated_at),
    CONSTRAINT fk_score_user FOREIGN KEY (user_id) REFERENCES sys_users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户安全评分表';

-- ============================================================
-- 5. 登录日志表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_user_login_logs (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    user_id         BIGINT UNSIGNED NULL     COMMENT 'FK->sys_users.id',
    admin_user_id   BIGINT UNSIGNED NULL     COMMENT 'FK->sys_admin_users.id',
    login_type      ENUM('wechat','phone','password') NOT NULL COMMENT '登录方式',
    ip_address      VARCHAR(45)     NULL     COMMENT '登录IP',
    device_info     VARCHAR(512)    NULL     COMMENT '设备信息',
    user_agent      VARCHAR(512)    NULL     COMMENT 'UA',
    success         TINYINT(1)      NOT NULL DEFAULT 1 COMMENT '是否成功',
    fail_reason     VARCHAR(128)    NULL     COMMENT '失败原因',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '登录时间',
    INDEX idx_user_id (user_id),
    INDEX idx_admin_user_id (admin_user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='登录日志表';

-- ============================================================
-- 6. 操作日志表
-- ============================================================
CREATE TABLE IF NOT EXISTS sys_operation_logs (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    admin_user_id   BIGINT UNSIGNED NULL     COMMENT 'FK->sys_admin_users.id',
    user_id         BIGINT UNSIGNED NULL     COMMENT 'FK->sys_users.id',
    action          VARCHAR(64)     NOT NULL COMMENT '操作动作',
    module          VARCHAR(64)     NOT NULL COMMENT '操作模块',
    target_type     VARCHAR(32)     NULL     COMMENT '操作对象类型',
    target_id       VARCHAR(64)     NULL     COMMENT '操作对象ID',
    detail          JSON            NULL     COMMENT '操作详情',
    ip_address      VARCHAR(45)     NULL     COMMENT '操作IP',
    user_agent      VARCHAR(512)    NULL     COMMENT 'UA',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_admin_user_id (admin_user_id),
    INDEX idx_module (module),
    INDEX idx_target (target_type, target_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- ============================================================
-- 7. AI模型表
-- ============================================================
CREATE TABLE IF NOT EXISTS ai_models (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '模型ID',
    name            VARCHAR(128)    NOT NULL COMMENT '模型名称',
    type            ENUM('text','image','audio','video') NOT NULL COMMENT '检测类型',
    version         VARCHAR(32)     NOT NULL COMMENT '版本号',
    provider        VARCHAR(64)     NOT NULL COMMENT '模型提供方',
    description     TEXT            NULL     COMMENT '描述',
    accuracy        DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '准确率(0-100)',
    avg_latency     INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '平均延迟(ms)',
    qps             INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '每秒查询数',
    status          ENUM('online','degraded','offline') NOT NULL DEFAULT 'offline' COMMENT '运行状态',
    config          JSON            NULL     COMMENT '扩展配置(端点/参数/密钥引用)',
    last_trained_at DATE            NULL     COMMENT '最后训练日期',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX uk_name_version (name, version),
    INDEX idx_type (type),
    INDEX idx_status (status),
    INDEX idx_provider (provider)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI模型表';

-- ============================================================
-- 8. 检测记录表
-- ============================================================
CREATE TABLE IF NOT EXISTS det_records (
    id                    BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    user_id               BIGINT UNSIGNED NOT NULL COMMENT 'FK->sys_users.id',
    type                  ENUM('text','image','audio','video') NOT NULL COMMENT '检测类型',
    content               TEXT            NULL     COMMENT '文本内容或媒体描述',
    media_url             VARCHAR(1024)   NULL     COMMENT '媒体文件URL',
    thumbnail_url         VARCHAR(1024)   NULL     COMMENT '缩略图URL',
    risk_level            ENUM('high','medium','low','none') NOT NULL DEFAULT 'none' COMMENT '风险等级',
    risk_score            DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT 'AI风险评分(0-100)',
    fraud_type            VARCHAR(64)     NULL     COMMENT '诈骗类型',
    fraud_type_confidence DECIMAL(5,2)    NULL     COMMENT '诈骗类型置信度',
    reason                TEXT            NULL     COMMENT '分析原因',
    suggestion            TEXT            NULL     COMMENT '防范建议',
    status                ENUM('pending','reviewed','dismissed') NOT NULL DEFAULT 'pending' COMMENT '审核状态',
    model_id              BIGINT UNSIGNED NULL     COMMENT 'FK->ai_models.id',
    model_name            VARCHAR(128)    NULL     COMMENT '模型名称(冗余)',
    reviewer_admin_id     BIGINT UNSIGNED NULL     COMMENT 'FK->sys_admin_users.id',
    review_note           TEXT            NULL     COMMENT '审核备注',
    reviewed_at           DATETIME        NULL     COMMENT '审核时间',
    extension             JSON            NULL     COMMENT '扩展字段',
    created_at            DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
    updated_at            DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_id (user_id),
    INDEX idx_type (type),
    INDEX idx_risk_level (risk_level),
    INDEX idx_fraud_type (fraud_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_user_type_status (user_id, type, status),
    INDEX fk_det_reviewer (reviewer_admin_id),
    INDEX fk_det_model (model_id),
    CONSTRAINT fk_det_user FOREIGN KEY (user_id) REFERENCES sys_users(id) ON DELETE CASCADE,
    CONSTRAINT fk_det_model FOREIGN KEY (model_id) REFERENCES ai_models(id) ON DELETE SET NULL,
    CONSTRAINT fk_det_reviewer FOREIGN KEY (reviewer_admin_id) REFERENCES sys_admin_users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测记录表';

-- ============================================================
-- 9. AI分析步骤表
-- ============================================================
CREATE TABLE IF NOT EXISTS det_analysis_steps (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    detection_id  BIGINT UNSIGNED NOT NULL COMMENT 'FK->det_records.id',
    step_number   TINYINT UNSIGNED NOT NULL COMMENT '步骤序号',
    step_name     VARCHAR(128)    NOT NULL COMMENT '步骤名称',
    description   TEXT            NULL     COMMENT '步骤描述',
    result        TEXT            NULL     COMMENT '步骤结果',
    confidence    DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '置信度',
    status        ENUM('success','warning','processing') NOT NULL DEFAULT 'processing' COMMENT '步骤状态',
    created_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_detection_id (detection_id),
    INDEX idx_detection_step (detection_id, step_number),
    CONSTRAINT fk_step_detection FOREIGN KEY (detection_id) REFERENCES det_records(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI分析步骤表';

-- ============================================================
-- 10. 检测媒体文件表
-- ============================================================
CREATE TABLE IF NOT EXISTS det_media (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    detection_id  BIGINT UNSIGNED NOT NULL COMMENT 'FK->det_records.id',
    media_type    ENUM('image','audio','video') NOT NULL COMMENT '媒体类型',
    file_url      VARCHAR(1024)   NOT NULL COMMENT '文件URL',
    file_size     BIGINT UNSIGNED NULL     COMMENT '文件大小(bytes)',
    duration      INT UNSIGNED    NULL     COMMENT '时长(秒)',
    format        VARCHAR(16)     NULL     COMMENT '文件格式',
    metadata      JSON            NULL     COMMENT '元数据',
    created_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_detection_id (detection_id),
    CONSTRAINT fk_media_detection FOREIGN KEY (detection_id) REFERENCES det_records(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测媒体文件表';

-- ============================================================
-- 11. AI检测任务表
-- ============================================================
CREATE TABLE IF NOT EXISTS ai_detection_tasks (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '任务ID',
    detection_id    BIGINT UNSIGNED NULL     COMMENT 'FK->det_records.id',
    model_id        BIGINT UNSIGNED NOT NULL COMMENT 'FK->ai_models.id',
    type            ENUM('text','image','audio','video') NOT NULL COMMENT '检测类型',
    input_preview   VARCHAR(1024)   NULL     COMMENT '输入内容摘要',
    status          ENUM('pending','running','completed','failed') NOT NULL DEFAULT 'pending' COMMENT '任务状态',
    risk_level      ENUM('high','medium','low','none') NULL COMMENT '检测结果-风险等级',
    risk_score      DECIMAL(5,2)    NULL     COMMENT '检测结果-风险评分',
    fraud_type      VARCHAR(64)     NULL     COMMENT '检测结果-诈骗类型',
    result          JSON            NULL     COMMENT '完整检测结果JSON',
    error_message   TEXT            NULL     COMMENT '错误信息',
    started_at      DATETIME        NULL     COMMENT '开始时间',
    completed_at    DATETIME        NULL     COMMENT '完成时间',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_detection_id (detection_id),
    INDEX idx_model_id (model_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    CONSTRAINT fk_task_detection FOREIGN KEY (detection_id) REFERENCES det_records(id) ON DELETE SET NULL,
    CONSTRAINT fk_task_model FOREIGN KEY (model_id) REFERENCES ai_models(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI检测任务表';

-- ============================================================
-- 12. 模型调用日志表
-- ============================================================
CREATE TABLE IF NOT EXISTS ai_call_logs (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    model_id        BIGINT UNSIGNED NULL     COMMENT 'FK->ai_models.id',
    task_id         BIGINT UNSIGNED NULL     COMMENT 'FK->ai_detection_tasks.id',
    model_name      VARCHAR(128)    NOT NULL COMMENT '模型名称(冗余)',
    type            ENUM('text','image','audio','video') NOT NULL COMMENT '调用类型',
    caller          VARCHAR(64)     NOT NULL COMMENT '调用来源(detection/chat/admin)',
    input_tokens    INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '输入Token数',
    output_tokens   INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '输出Token数',
    latency         INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '响应延迟(ms)',
    success         TINYINT(1)      NOT NULL DEFAULT 1 COMMENT '是否成功',
    error_message   TEXT            NULL     COMMENT '错误信息',
    request_data    JSON            NULL     COMMENT '请求数据摘要',
    response_data   JSON            NULL     COMMENT '响应数据摘要',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '调用时间',
    INDEX idx_model_id (model_id),
    INDEX idx_task_id (task_id),
    INDEX idx_type (type),
    INDEX idx_success (success),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型调用日志表';

-- ============================================================
-- 13. 内容资讯表
-- ============================================================
CREATE TABLE IF NOT EXISTS cms_contents (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '内容ID',
    title           VARCHAR(256)    NOT NULL COMMENT '标题',
    type            ENUM('news','case') NOT NULL DEFAULT 'news' COMMENT '内容类型',
    category        VARCHAR(64)     NULL     COMMENT '所属分类',
    summary         VARCHAR(1024)   NULL     COMMENT '摘要',
    content         LONGTEXT        NULL     COMMENT '正文(富文本HTML)',
    cover_url       VARCHAR(512)    NULL     COMMENT '封面图URL',
    status          ENUM('draft','published','archived') NOT NULL DEFAULT 'draft' COMMENT '发布状态',
    view_count      INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '浏览次数',
    published_at    DATETIME        NULL     COMMENT '发布时间',
    created_by      BIGINT UNSIGNED NULL     COMMENT 'FK->sys_admin_users.id',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted_at      DATETIME        NULL     COMMENT '软删除',
    INDEX idx_type (type),
    INDEX idx_category (category),
    INDEX idx_status (status),
    INDEX idx_published_at (published_at),
    INDEX idx_deleted_at (deleted_at),
    INDEX fk_content_creator (created_by),
    CONSTRAINT fk_content_creator FOREIGN KEY (created_by) REFERENCES sys_admin_users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='内容资讯表';

-- ============================================================
-- 14. 内容分类表
-- ============================================================
CREATE TABLE IF NOT EXISTS cms_categories (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '分类ID',
    name            VARCHAR(64)     NOT NULL COMMENT '分类名称',
    slug            VARCHAR(64)     NOT NULL COMMENT '标识符',
    type            ENUM('news','case','course') NOT NULL COMMENT '对应的内容类型',
    parent_id       BIGINT UNSIGNED NULL     COMMENT '父分类ID',
    sort_order      INT             NOT NULL DEFAULT 0 COMMENT '排序',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX uk_slug (slug),
    INDEX idx_type (type),
    INDEX idx_parent_id (parent_id),
    CONSTRAINT fk_category_parent FOREIGN KEY (parent_id) REFERENCES cms_categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='内容分类表';

-- ============================================================
-- 15. 课程表
-- ============================================================
CREATE TABLE IF NOT EXISTS cms_courses (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '课程ID',
    title           VARCHAR(256)    NOT NULL COMMENT '课程标题',
    type            ENUM('course','quiz') NOT NULL DEFAULT 'course' COMMENT '类型',
    difficulty      ENUM('easy','medium','hard') NOT NULL DEFAULT 'easy' COMMENT '难度',
    description     TEXT            NULL     COMMENT '课程介绍',
    cover_url       VARCHAR(512)    NULL     COMMENT '封面图',
    tags            JSON            NULL     COMMENT '标签',
    status          ENUM('draft','published','archived') NOT NULL DEFAULT 'draft' COMMENT '发布状态',
    student_count   INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '学习人数',
    chapter_count   INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '章节数',
    quiz_count      INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '题目数',
    published_at    DATETIME        NULL     COMMENT '发布时间',
    created_by      BIGINT UNSIGNED NULL     COMMENT 'FK->sys_admin_users.id',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_type (type),
    INDEX idx_difficulty (difficulty),
    INDEX idx_status (status),
    INDEX idx_student_count (student_count),
    INDEX fk_course_creator (created_by),
    CONSTRAINT fk_course_creator FOREIGN KEY (created_by) REFERENCES sys_admin_users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='课程表';

-- ============================================================
-- 16. 课程章节表
-- ============================================================
CREATE TABLE IF NOT EXISTS cms_course_chapters (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '章节ID',
    course_id       BIGINT UNSIGNED NOT NULL COMMENT 'FK->cms_courses.id',
    title           VARCHAR(256)    NOT NULL COMMENT '章节标题',
    content         LONGTEXT        NULL     COMMENT '章节内容(富文本)',
    sort_order      INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '排序',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_course_id (course_id),
    INDEX idx_course_order (course_id, sort_order),
    CONSTRAINT fk_chapter_course FOREIGN KEY (course_id) REFERENCES cms_courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='课程章节表';

-- ============================================================
-- 17. 题目表
-- ============================================================
CREATE TABLE IF NOT EXISTS cms_quizzes (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '题目ID',
    course_id       BIGINT UNSIGNED NOT NULL COMMENT 'FK->cms_courses.id',
    question        TEXT            NOT NULL COMMENT '题目内容',
    options         JSON            NOT NULL COMMENT '选项数组(4个)',
    correct_index   TINYINT UNSIGNED NOT NULL COMMENT '正确答案索引(0-3)',
    explanation     TEXT            NULL     COMMENT '答案解析',
    sort_order      INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '排序',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_course_id (course_id),
    INDEX idx_course_order (course_id, sort_order),
    CONSTRAINT fk_quiz_course FOREIGN KEY (course_id) REFERENCES cms_courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='题目表';

-- ============================================================
-- 18. 用户学习进度表
-- ============================================================
CREATE TABLE IF NOT EXISTS learn_user_progress (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    user_id             BIGINT UNSIGNED NOT NULL COMMENT 'FK->sys_users.id',
    course_id           BIGINT UNSIGNED NOT NULL COMMENT 'FK->cms_courses.id',
    progress            DECIMAL(5,2)    NOT NULL DEFAULT 0.00 COMMENT '完成进度(0-100)',
    completed_chapters  INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '已完成章节数',
    total_chapters      INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '总章节数',
    last_study_at       DATETIME        NULL     COMMENT '最后学习时间',
    completed_at        DATETIME        NULL     COMMENT '完成时间',
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX uk_user_course (user_id, course_id),
    INDEX idx_completed_at (completed_at),
    INDEX fk_progress_course (course_id),
    CONSTRAINT fk_progress_user FOREIGN KEY (user_id) REFERENCES sys_users(id) ON DELETE CASCADE,
    CONSTRAINT fk_progress_course FOREIGN KEY (course_id) REFERENCES cms_courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户学习进度表';

-- ============================================================
-- 19. 用户答题记录表
-- ============================================================
CREATE TABLE IF NOT EXISTS learn_user_quiz_records (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    user_id         BIGINT UNSIGNED NOT NULL COMMENT 'FK->sys_users.id',
    course_id       BIGINT UNSIGNED NOT NULL COMMENT 'FK->cms_courses.id',
    quiz_id         BIGINT UNSIGNED NOT NULL COMMENT 'FK->cms_quizzes.id',
    selected_index  TINYINT UNSIGNED NOT NULL COMMENT '用户选择的答案索引',
    is_correct      TINYINT(1)      NOT NULL DEFAULT 0 COMMENT '是否正确',
    answered_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '答题时间',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_course_id (course_id),
    INDEX idx_quiz_id (quiz_id),
    INDEX idx_user_course (user_id, course_id),
    CONSTRAINT fk_qr_user FOREIGN KEY (user_id) REFERENCES sys_users(id) ON DELETE CASCADE,
    CONSTRAINT fk_qr_course FOREIGN KEY (course_id) REFERENCES cms_courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_qr_quiz FOREIGN KEY (quiz_id) REFERENCES cms_quizzes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户答题记录表';

-- ============================================================
-- 20. 附加表 (计划中未包含在 ORM 的表)
-- ============================================================

-- 家庭守护关系表
CREATE TABLE IF NOT EXISTS guardian_relations (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    guardian_id     BIGINT UNSIGNED NOT NULL COMMENT '监护人用户ID',
    ward_id         BIGINT UNSIGNED NOT NULL COMMENT '被守护人用户ID',
    relation        VARCHAR(32)     NULL     COMMENT '关系(父母/配偶/子女/其他)',
    status          ENUM('pending','active','rejected') NOT NULL DEFAULT 'pending' COMMENT '绑定状态',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_guardian (guardian_id),
    INDEX idx_ward (ward_id),
    UNIQUE INDEX uk_pair (guardian_id, ward_id),
    CONSTRAINT fk_gr_guardian FOREIGN KEY (guardian_id) REFERENCES sys_users(id) ON DELETE CASCADE,
    CONSTRAINT fk_gr_ward FOREIGN KEY (ward_id) REFERENCES sys_users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='家庭守护关系表';

-- 风险检测规则表
CREATE TABLE IF NOT EXISTS risk_rules (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    name            VARCHAR(128)    NOT NULL COMMENT '规则名称',
    type            ENUM('text','image','audio','video') NOT NULL DEFAULT 'text' COMMENT '检测类型',
    fraud_type      VARCHAR(64)     NOT NULL COMMENT '诈骗类型',
    risk_level      ENUM('high','medium','low') NOT NULL COMMENT '默认风险等级',
    keywords        JSON            NULL     COMMENT '关键词列表',
    description     TEXT            NULL     COMMENT '规则描述',
    status          ENUM('active','disabled') NOT NULL DEFAULT 'active' COMMENT '状态',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='风险检测规则表';

-- 举报记录表
CREATE TABLE IF NOT EXISTS report_records (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    reporter_id     BIGINT UNSIGNED NULL     COMMENT '举报人',
    target_type     VARCHAR(32)     NULL     COMMENT '举报对象类型',
    target_id       VARCHAR(64)     NULL     COMMENT '举报对象ID',
    reason          VARCHAR(256)    NULL     COMMENT '举报原因',
    detail          TEXT            NULL     COMMENT '举报详情',
    status          ENUM('pending','reviewed','dismissed') NOT NULL DEFAULT 'pending' COMMENT '处理状态',
    handler_id      BIGINT UNSIGNED NULL     COMMENT '处理人',
    handle_note     TEXT            NULL     COMMENT '处理备注',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    handled_at      DATETIME        NULL     COMMENT '处理时间',
    INDEX idx_status (status),
    INDEX idx_reporter (reporter_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='举报记录表';

-- AI知识库表
CREATE TABLE IF NOT EXISTS ai_knowledge_bases (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    name            VARCHAR(128)    NOT NULL COMMENT '知识库名称',
    description     TEXT            NULL     COMMENT '描述',
    doc_count       INT UNSIGNED    NOT NULL DEFAULT 0 COMMENT '文档数',
    status          ENUM('active','building','disabled') NOT NULL DEFAULT 'active' COMMENT '状态',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI知识库表';

-- AI知识库文档表
CREATE TABLE IF NOT EXISTS ai_knowledge_docs (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    kb_id           BIGINT UNSIGNED NOT NULL COMMENT 'FK->ai_knowledge_bases.id',
    title           VARCHAR(256)    NOT NULL COMMENT '标题',
    content         LONGTEXT        NULL     COMMENT '文档内容',
    source_url      VARCHAR(512)    NULL     COMMENT '来源URL',
    status          ENUM('pending','indexed','failed') NOT NULL DEFAULT 'pending' COMMENT '状态',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_kb_id (kb_id),
    CONSTRAINT fk_kd_kb FOREIGN KEY (kb_id) REFERENCES ai_knowledge_bases(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='知识库文档表';

-- AI Prompt模板表
CREATE TABLE IF NOT EXISTS ai_prompt_templates (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    name                VARCHAR(128)    NOT NULL COMMENT '模板名称',
    type                ENUM('text','image','audio','video') NOT NULL COMMENT '适用类型',
    category            VARCHAR(64)     NULL     COMMENT '分类(detect/chat/evaluate)',
    system_prompt       TEXT            NULL     COMMENT '系统提示词',
    user_prompt_template TEXT           NULL     COMMENT '用户提示词模板',
    variables           JSON            NULL     COMMENT '模板变量定义',
    status              ENUM('active','draft','archived') NOT NULL DEFAULT 'draft' COMMENT '状态',
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI Prompt模板表';

-- 系统配置表
CREATE TABLE IF NOT EXISTS sys_configs (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    config_key      VARCHAR(64)     NOT NULL COMMENT '配置键',
    config_value    TEXT            NULL     COMMENT '配置值',
    config_type     ENUM('string','number','boolean','json') NOT NULL DEFAULT 'string' COMMENT '配置值类型',
    description     VARCHAR(256)    NULL     COMMENT '说明',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    updated_by      BIGINT UNSIGNED NULL     COMMENT '修改人',
    UNIQUE INDEX uk_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- 通知模板表
CREATE TABLE IF NOT EXISTS sys_notification_templates (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
    name            VARCHAR(128)    NOT NULL COMMENT '模板名称',
    type            ENUM('sms','wechat','app_push','email') NOT NULL COMMENT '通知类型',
    title_template  VARCHAR(256)    NULL     COMMENT '标题模板',
    body_template   TEXT            NULL     COMMENT '内容模板',
    variables       JSON            NULL     COMMENT '可用变量列表',
    status          ENUM('active','disabled') NOT NULL DEFAULT 'active' COMMENT '状态',
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知模板表';

-- ===== 采集端 API（APK com.fanzha.app）新增表：2026-09-13 =====
CREATE TABLE IF NOT EXISTS `fraud_devices` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '设备ID',
  `device_id` VARCHAR(128) NOT NULL COMMENT '采集端设备标识(APK 生成)',
  `name` VARCHAR(128) DEFAULT NULL COMMENT '设备名称',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_device_id` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='反诈采集端设备表';

CREATE TABLE IF NOT EXISTS `fraud_messages` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '记录ID',
  `device_id` VARCHAR(128) DEFAULT NULL COMMENT '采集端设备标识',
  `source` ENUM('sms','wechat','qq') NOT NULL DEFAULT 'sms' COMMENT '采集来源（与 FraudMessage ORM 保持一致）',
  `sender` VARCHAR(128) DEFAULT NULL COMMENT '发送方',
  `content` TEXT DEFAULT NULL COMMENT '短信/微信文本',
  `client_ts` BIGINT DEFAULT NULL COMMENT '客户端时间戳(ms)',
  `risk_level` ENUM('high','medium','low','none') NOT NULL DEFAULT 'none' COMMENT '风险等级',
  `risk_score` DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT 'AI风险评分(0-100)',
  `reason` TEXT DEFAULT NULL COMMENT '分析原因',
  `hit_rules` JSON DEFAULT NULL COMMENT '命中规则列表',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '采集时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_device_id` (`device_id`),
  KEY `idx_source` (`source`),
  KEY `idx_risk_level` (`risk_level`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='反诈采集端消息检测记录表';

-- ============================================================
-- 21. 预警记录表 (《真实业务接入计划.md》§9.5(2)，与 guardian_alerts 一期并存不混用)
-- ============================================================
CREATE TABLE IF NOT EXISTS `alert_records` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '预警ID',
  `detect_record_id` BIGINT UNSIGNED DEFAULT NULL COMMENT 'FK->det_records.id 触发本次预警的检测记录',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '接收预警的用户ID FK->sys_users.id',
  `guardian_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '监护人ID(推送对象为监护人时填写) FK->sys_users.id',
  `risk_level` ENUM('high','medium','low','none') NOT NULL DEFAULT 'none' COMMENT '风险等级(取自AI网关返回)',
  `source` ENUM('mp_weixin','android_app','backend_job','admin') NOT NULL DEFAULT 'mp_weixin' COMMENT '来源端',
  `content_summary` VARCHAR(255) DEFAULT NULL COMMENT '触发内容摘要',
  `channel` ENUM('subscribe_msg','sms','none') NOT NULL DEFAULT 'none' COMMENT '实际使用通道',
  `push_status` ENUM('pending','sent','failed','skipped') NOT NULL DEFAULT 'pending' COMMENT '推送状态',
  `handle_status` ENUM('unread','read','handled') NOT NULL DEFAULT 'unread' COMMENT '处理状态',
  `pushed_at` DATETIME DEFAULT NULL COMMENT '推送完成时间',
  `read_at` DATETIME DEFAULT NULL COMMENT '用户查看时间',
  `fail_reason` VARCHAR(255) DEFAULT NULL COMMENT '失败原因',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '预警时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_created` (`user_id`,`created_at`),
  KEY `idx_guardian` (`guardian_id`),
  KEY `idx_risk_level` (`risk_level`),
  KEY `idx_push_status` (`push_status`),
  KEY `idx_handle_status` (`handle_status`),
  CONSTRAINT `fk_ar_user` FOREIGN KEY (`user_id`) REFERENCES `sys_users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='预警记录表';

-- 存量库升级（已建过库的环境按需执行，新库无需执行）：
-- ALTER TABLE `sys_users` ADD COLUMN `extension` JSON NULL COMMENT '扩展字段(订阅消息额度池 sub_msg_quota 等)';
-- 采集来源 ENUM 补 'qq'（FraudMessage ORM 已含 qq，旧库若未改会导致 QQ 采集落库报 50030）：
-- ALTER TABLE `fraud_messages` MODIFY COLUMN `source` ENUM('sms','wechat','qq') NOT NULL DEFAULT 'sms' COMMENT '采集来源';

