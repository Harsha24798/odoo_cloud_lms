# -*- coding: utf-8 -*-
{
    'name': 'Module Name',
    'version': '17.0.1.0.0',
    'category': 'Education',  # Or: Sales, Accounting, Human Resources, etc.
    'summary': 'Brief module description',
    'description': """
        Detailed module description
        ===========================
        
        Key Features:
        -------------
        * Feature 1
        * Feature 2
        * Feature 3
        
        Technical Details:
        ------------------
        * Odoo version: 17.0
        * Python version: 3.10+
        * Database: PostgreSQL 14+
    """,
    
    # Author & Contact
    'author': 'Your Name/Company',
    'website': 'https://yourwebsite.com',
    'license': 'LGPL-3',
    
    # Dependencies
    'depends': [
        'base',
        'mail',
        'web',
        # Add other module dependencies
    ],
    
    # Data files - IMPORTANT: Order matters!
    'data': [
        # 1. Security files (MUST be first)
        'security/security.xml',
        'security/ir.model.access.csv',
        
        # 2. Data files
        'data/sequence.xml',
        'data/categories.xml',
        
        # 3. Views
        'views/model_name_view.xml',
        'views/menu.xml',
        
        # 4. Reports
        'report/report_template.xml',
        
        # 5. Wizards
        'wizard/wizard_view.xml',
    ],
    
    # Demo data (loaded only in demo mode)
    'demo': [
        'demo/demo_data.xml',
    ],
    
    # Static files
    'assets': {
        'web.assets_backend': [
            'module_name/static/src/css/styles.css',
            'module_name/static/src/js/widget.js',
            'module_name/static/src/xml/templates.xml',
        ],
        'web.assets_frontend': [
            'module_name/static/src/css/portal.css',
            'module_name/static/src/js/portal.js',
        ],
    },
    
    # Module classification
    'application': True,     # True if standalone application
    'installable': True,     # Can be installed
    'auto_install': False,   # Auto-install if dependencies met
    
    # Module images
    'images': [
        'static/description/banner.png',
        'static/description/icon.png',
    ],
    
    # External dependencies (optional)
    'external_dependencies': {
        'python': [
            # 'requests',
            # 'pandas',
        ],
        'bin': [
            # 'wkhtmltopdf',
        ],
    },
    
    # Price (for Odoo Apps Store)
    # 'price': 0.00,
    # 'currency': 'USD',
    
    # Support & Documentation
    # 'support': 'support@yourcompany.com',
    # 'live_test_url': 'https://demo.yourwebsite.com',
}
