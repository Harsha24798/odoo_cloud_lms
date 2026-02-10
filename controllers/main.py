# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class LMSMainController(http.Controller):
    """Public routes for LMS course browsing"""
    
    @http.route('/courses', type='http', auth='public', website=True, sitemap=True)
    def course_catalog(self, **kwargs):
        """Course catalog page"""
        # Get search parameters
        search = kwargs.get('search', '')
        category_id = kwargs.get('category')
        tag_ids = kwargs.get('tags', '').split(',') if kwargs.get('tags') else []
        level = kwargs.get('level')
        sort_by = kwargs.get('sort_by', 'popular')
        
        # Build domain
        domain = [('state', '=', 'published')]
        
        if search:
            domain += ['|', '|',
                      ('name', 'ilike', search),
                      ('short_description', 'ilike', search),
                      ('description', 'ilike', search)]
        
        if category_id:
            domain += [('category_id', 'child_of', int(category_id))]
        
        if tag_ids:
            tag_ids = [int(t) for t in tag_ids if t.isdigit()]
            if tag_ids:
                domain += [('tag_ids', 'in', tag_ids)]
        
        if level:
            domain += [('level', '=', level)]
        
        # Get courses with sorting
        Course = request.env['lms.course'].sudo()
        
        sort_mapping = {
            'popular': 'enrollment_count desc',
            'newest': 'create_date desc',
            'rating': 'average_rating desc',
            'price_low': 'price asc',
            'price_high': 'price desc',
            'name': 'name asc',
        }
        order = sort_mapping.get(sort_by, 'enrollment_count desc')
        
        # Pagination
        page = kwargs.get('page', 1)
        per_page = 12
        courses_count = Course.search_count(domain)
        pager = portal_pager(
            url='/courses',
            total=courses_count,
            page=page,
            step=per_page,
            url_args=kwargs,
        )
        
        courses = Course.search(domain, order=order, limit=per_page, offset=pager['offset'])
        
        # Get sidebar data
        categories = request.env['lms.course.category'].sudo().search([])
        tags = request.env['lms.course.tag'].sudo().search([])
        levels = dict(Course._fields['level'].selection)
        
        values = {
            'courses': courses,
            'categories': categories,
            'tags': tags,
            'levels': levels,
            'search': search,
            'selected_category': int(category_id) if category_id else None,
            'selected_tags': tag_ids,
            'selected_level': level,
            'sort_by': sort_by,
            'pager': pager,
            'courses_count': courses_count,
        }
        
        return request.render('cloud_lms.course_catalog', values)
    
    @http.route('/course/<model("lms.course"):course>', type='http', auth='public', website=True, sitemap=True)
    def course_detail(self, course, **kwargs):
        """Course detail page"""
        # Check if course is published
        if course.state != 'published':
            return request.render('cloud_lms.course_not_found')
        
        # Check if user is enrolled
        user = request.env.user
        enrollment = None
        is_enrolled = False
        can_enroll = True
        
        if user and user != request.env.ref('base.public_user'):
            enrollment = request.env['lms.enrollment'].sudo().search([
                ('student_id', '=', user.id),
                ('course_id', '=', course.id)
            ], limit=1)
            is_enrolled = bool(enrollment)
            
            # Check if can enroll (prerequisites, max students, etc.)
            if not is_enrolled:
                # Check prerequisites
                if course.prerequisite_ids:
                    completed_courses = request.env['lms.enrollment'].sudo().search([
                        ('student_id', '=', user.id),
                        ('state', '=', 'completed'),
                        ('course_id', 'in', course.prerequisite_ids.ids)
                    ]).mapped('course_id')
                    if len(completed_courses) < len(course.prerequisite_ids):
                        can_enroll = False
                
                # Check max students
                if course.max_students > 0 and course.enrollment_count >= course.max_students:
                    can_enroll = False
        
        # Get course content structure
        chapters = course.chapter_ids.sorted(key=lambda c: c.sequence)
        
        # Get related courses
        related_domain = [
            ('state', '=', 'published'),
            ('id', '!=', course.id),
        ]
        if course.category_id:
            related_domain += [('category_id', '=', course.category_id.id)]
        related_courses = request.env['lms.course'].sudo().search(
            related_domain, limit=4, order='enrollment_count desc'
        )
        
        # Get instructor info
        instructor = course.instructor_id
        
        # Get reviews/ratings (if Phase 11 implemented)
        reviews = []
        
        values = {
            'course': course,
            'chapters': chapters,
            'enrollment': enrollment,
            'is_enrolled': is_enrolled,
            'can_enroll': can_enroll,
            'related_courses': related_courses,
            'instructor': instructor,
            'reviews': reviews,
            'main_object': course,  # For breadcrumbs
        }
        
        return request.render('cloud_lms.course_detail', values)
    
    @http.route('/course/<model("lms.course"):course>/enroll', type='http', auth='user', website=True, methods=['POST'])
    def course_enroll(self, course, **kwargs):
        """Enroll in a course"""
        user = request.env.user
        
        # Check if already enrolled
        existing = request.env['lms.enrollment'].sudo().search([
            ('student_id', '=', user.id),
            ('course_id', '=', course.id)
        ])
        
        if existing:
            return request.redirect(f'/my/courses/{course.id}')
        
        # Create enrollment
        enrollment = request.env['lms.enrollment'].sudo().create({
            'student_id': user.id,
            'course_id': course.id,
            'state': 'enrolled',
        })
        
        return request.redirect(f'/my/courses/{course.id}')
    
    @http.route('/instructors', type='http', auth='public', website=True, sitemap=True)
    def instructor_list(self, **kwargs):
        """List of instructors"""
        # Get all instructors who have at least one published course
        instructors = request.env['res.users'].sudo().search([
            ('course_ids', '!=', False),
        ])
        
        # Filter to only those with published courses
        instructor_data = []
        for instructor in instructors:
            published_courses = instructor.course_ids.filtered(lambda c: c.state == 'published')
            if published_courses:
                total_students = sum(published_courses.mapped('enrollment_count'))
                instructor_data.append({
                    'instructor': instructor,
                    'course_count': len(published_courses),
                    'student_count': total_students,
                    'courses': published_courses[:3],  # Show first 3 courses
                })
        
        values = {
            'instructors': instructor_data,
        }
        
        return request.render('cloud_lms.instructor_list', values)
    
    @http.route('/instructor/<model("res.users"):instructor>', type='http', auth='public', website=True, sitemap=True)
    def instructor_profile(self, instructor, **kwargs):
        """Instructor profile page"""
        # Get instructor's published courses
        courses = instructor.course_ids.filtered(lambda c: c.state == 'published')
        
        # Calculate statistics
        total_students = sum(courses.mapped('enrollment_count'))
        total_lessons = sum(courses.mapped('lesson_count'))
        avg_rating = sum(courses.mapped('average_rating')) / len(courses) if courses else 0
        
        values = {
            'instructor': instructor,
            'courses': courses,
            'total_students': total_students,
            'total_courses': len(courses),
            'total_lessons': total_lessons,
            'avg_rating': avg_rating,
        }
        
        return request.render('cloud_lms.instructor_profile', values)
