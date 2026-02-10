# -*- coding: utf-8 -*-
{
    'name': 'EduFlow LMS',
    'version': '17.0.1.0.0',
    'category': 'Education',
    'summary': 'Complete Learning Management System for Online Courses',
    'description': """
        EduFlow LMS - Comprehensive Learning Management System
        ======================================================

        Features:
        ---------
        * Course Management (Categories, Chapters, Lessons)
        * Student Enrollment & Progress Tracking
        * Quiz & Assessment System
        * Certificate Generation
        * Instructor Portal
        * Student Portal
        * Video Streaming Support
        * Discussion Forums
        * Course Reviews & Ratings

        This module provides a complete solution for online education platforms,
        corporate training, and educational institutions.
    """,
    'author': 'Harsha Madushan',
    'website': 'https://github.com/Harsha24798/odoo_cloud_lms',
    'license': 'LGPL-3',
    'depends': [
        'base',           # Core Odoo framework (always required)
        'mail',           # Messaging/chatter functionality
        'web',            # Web interface
        'portal',         # Student/instructor portal access
        'website',        # Public website for course catalog
    ],
    'data': [
        # Security files (MUST be first!)
        'security/security.xml',
        'security/ir.model.access.csv',

        # Data files
        'data/sequence.xml',
        'data/enrollment_sequence.xml',
        'data/certificate_sequence.xml',
        'data/cron_jobs.xml',
        'data/activity_types.xml',

        # Views
        'views/course_view.xml',
        'views/chapter_view.xml',
        'views/lesson_view.xml',
        'views/enrollment_view.xml',
        'views/lesson_progress_view.xml',
        'views/quiz_view.xml',
        'views/quiz_attempt_view.xml',
        'views/certificate_template_view.xml',
        'views/certificate_view.xml',
        
        # Portal & Website Templates (Phase 10)
        # 'views/assets.xml',  # Temporarily disabled - assets not loading yet
        'views/portal_templates.xml',
        'views/course_templates.xml',
        'views/lesson_templates.xml',
        'views/forum_templates.xml',
        
        # Reports (must be before email templates that reference them)
        'reports/certificate_report.xml',
        
        # Email Templates & Automation (Phase 11)
        'data/certificate_email_template.xml',
        'data/email_templates.xml',
        # 'data/automated_actions.xml',  # Temporarily disabled - schema validation issue
        
        # Analytics Views (Phase 5)
        'views/enrollment_analytics_view.xml',
        'views/quiz_analytics_view.xml',
        'views/lesson_progress_analytics_view.xml',
        
        'views/menu.xml',
    ],
    'demo': [
        # Demo data for testing and demonstration
        'demo/demo_users.xml',            # Users with LMS roles
        'demo/demo_categories.xml',      # Categories and Tags
        'demo/demo_courses.xml',          # Course records
        'demo/demo_chapters_lessons.xml', # Chapters and Lessons
        'demo/demo_enrollments.xml',      # Student enrollments
        'demo/demo_lesson_progress.xml',  # Lesson progress tracking
        'demo/demo_quizzes.xml',          # Quiz & Assessment data
        'demo/demo_certificates.xml',     # Certificate templates
    ],
    'assets': {
        # Frontend assets (CSS, JS)
        # 'web.assets_backend': [
        #     'cloud_lms/static/src/css/lms.css',
        #     'cloud_lms/static/src/js/lms.js',
        # ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'application': True,      # Shows in main app menu
    'auto_install': False,    # Don't auto-install
    'sequence': 1,
}
