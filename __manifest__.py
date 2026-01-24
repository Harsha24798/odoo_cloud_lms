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
    ],
    'data': [
        # Security files will be loaded first
        # 'security/security.xml',
        # 'security/ir.model.access.csv',

        # Data files
        'data/sequence.xml',

        # Views
        'views/course_view.xml',
        'views/chapter_view.xml',
        'views/lesson_view.xml',
        'views/menu.xml',
    ],
    'demo': [
        # Demo data for testing
        # 'demo/demo_data.xml',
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
