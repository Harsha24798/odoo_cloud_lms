# -*- coding: utf-8 -*-

from odoo import http, _, fields
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError, UserError
import json


class LMSPortalController(CustomerPortal):
    """Portal routes for students and instructors"""
    
    def _prepare_home_portal_values(self, counters):
        """Add LMS counters to portal home"""
        values = super()._prepare_home_portal_values(counters)
        user = request.env.user
        
        if 'enrollment_count' in counters:
            enrollments = request.env['lms.enrollment'].search_count([
                ('student_id', '=', user.id),
                ('state', 'in', ['enrolled', 'in_progress'])
            ])
            values['enrollment_count'] = enrollments
        
        if 'certificate_count' in counters:
            certificates = request.env['lms.certificate'].search_count([
                ('student_id', '=', user.id),
                ('state', '=', 'issued')
            ])
            values['certificate_count'] = certificates
        
        return values
    
    # ===== STUDENT DASHBOARD =====
    
    @http.route('/my/courses', type='http', auth='user', website=True)
    def my_courses(self, **kwargs):
        """Student's enrolled courses dashboard"""
        user = request.env.user
        
        # Get filter parameters
        status = kwargs.get('status', 'all')
        search = kwargs.get('search', '')
        
        # Build domain
        domain = [('student_id', '=', user.id)]
        
        if status != 'all':
            domain += [('state', '=', status)]
        
        if search:
            domain += [('course_id.name', 'ilike', search)]
        
        # Get enrollments
        enrollments = request.env['lms.enrollment'].search(domain, order='create_date desc')
        
        # Group by state
        enrolled = enrollments.filtered(lambda e: e.state == 'enrolled')
        in_progress = enrollments.filtered(lambda e: e.state == 'in_progress')
        completed = enrollments.filtered(lambda e: e.state == 'completed')
        
        values = {
            'enrollments': enrollments,
            'enrolled': enrolled,
            'in_progress': in_progress,
            'completed': completed,
            'status': status,
            'search': search,
            'page_name': 'my_courses',
        }
        
        return request.render('cloud_lms.portal_my_courses', values)
    
    @http.route('/my/courses/<int:course_id>', type='http', auth='user', website=True)
    def my_course_detail(self, course_id, **kwargs):
        """Single course view for enrolled student"""
        user = request.env.user
        
        # Get enrollment
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', course_id)
        ], limit=1)
        
        if not enrollment:
            return request.redirect('/courses')
        
        course = enrollment.course_id
        
        # Get course structure with progress
        chapters = []
        for chapter in course.chapter_ids.sorted(key=lambda c: c.sequence):
            lessons = []
            for lesson in chapter.lesson_ids.sorted(key=lambda l: l.sequence):
                # Get lesson progress
                progress = request.env['lms.lesson.progress'].search([
                    ('enrollment_id', '=', enrollment.id),
                    ('lesson_id', '=', lesson.id)
                ], limit=1)
                
                lessons.append({
                    'lesson': lesson,
                    'progress': progress,
                    'is_completed': progress.is_completed if progress else False,
                    'completion_rate': progress.completion_rate if progress else 0,
                })
            
            chapters.append({
                'chapter': chapter,
                'lessons': lessons,
            })
        
        # Get quiz attempts
        quiz_attempts = request.env['lms.quiz.attempt'].search([
            ('enrollment_id', '=', enrollment.id)
        ], order='create_date desc')
        
        # Get forum posts for this course
        forum_posts = request.env['lms.forum.post'].search([
            ('course_id', '=', course_id),
            ('state', '=', 'published')
        ], limit=5, order='is_pinned desc, last_activity_date desc')
        
        values = {
            'enrollment': enrollment,
            'course': course,
            'chapters': chapters,
            'quiz_attempts': quiz_attempts,
            'forum_posts': forum_posts,
            'page_name': 'course_detail',
        }
        
        return request.render('cloud_lms.portal_course_detail', values)
    
    @http.route('/my/lesson/<int:lesson_id>', type='http', auth='user', website=True)
    def lesson_viewer(self, lesson_id, **kwargs):
        """Lesson viewer with video player"""
        user = request.env.user
        lesson = request.env['lms.lesson'].browse(lesson_id)
        
        if not lesson.exists():
            return request.not_found()
        
        # Get enrollment
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', lesson.course_id.id)
        ], limit=1)
        
        if not enrollment and not lesson.is_preview:
            return request.redirect(f'/course/{lesson.course_id.id}')
        
        # Get or create lesson progress
        progress = request.env['lms.lesson.progress'].search([
            ('enrollment_id', '=', enrollment.id if enrollment else False),
            ('lesson_id', '=', lesson_id)
        ], limit=1)
        
        if not progress and enrollment:
            progress = request.env['lms.lesson.progress'].create({
                'enrollment_id': enrollment.id,
                'lesson_id': lesson_id,
            })
        
        # Get navigation (previous/next lessons)
        all_lessons = lesson.course_id.mapped('chapter_ids.lesson_ids').sorted(key=lambda l: (l.chapter_id.sequence, l.sequence))
        current_index = list(all_lessons.ids).index(lesson_id) if lesson_id in all_lessons.ids else -1
        
        prev_lesson = all_lessons[current_index - 1] if current_index > 0 else None
        next_lesson = all_lessons[current_index + 1] if current_index < len(all_lessons) - 1 else None
        
        # Get lesson quiz if exists
        lesson_quiz = request.env['lms.quiz'].search([
            ('lesson_id', '=', lesson_id)
        ], limit=1)
        
        values = {
            'lesson': lesson,
            'course': lesson.course_id,
            'enrollment': enrollment,
            'progress': progress,
            'prev_lesson': prev_lesson,
            'next_lesson': next_lesson,
            'lesson_quiz': lesson_quiz,
            'page_name': 'lesson_viewer',
        }
        
        return request.render('cloud_lms.portal_lesson_viewer', values)
    
    @http.route('/my/lesson/<int:lesson_id>/mark_complete', type='json', auth='user')
    def mark_lesson_complete(self, lesson_id, **kwargs):
        """Mark lesson as complete"""
        user = request.env.user
        lesson = request.env['lms.lesson'].browse(lesson_id)
        
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', lesson.course_id.id)
        ], limit=1)
        
        if not enrollment:
            return {'error': 'Not enrolled'}
        
        progress = request.env['lms.lesson.progress'].search([
            ('enrollment_id', '=', enrollment.id),
            ('lesson_id', '=', lesson_id)
        ], limit=1)
        
        if progress:
            progress.write({
                'is_completed': True,
                'completion_date': fields.Datetime.now(),
                'completion_rate': 100,
            })
        
        return {'success': True, 'completion_rate': enrollment.completion_rate}
    
    @http.route('/my/lesson/<int:lesson_id>/save_progress', type='json', auth='user')
    def save_lesson_progress(self, lesson_id, progress_data, **kwargs):
        """Save lesson progress (video position, time spent, etc.)"""
        user = request.env.user
        lesson = request.env['lms.lesson'].browse(lesson_id)
        
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', lesson.course_id.id)
        ], limit=1)
        
        if not enrollment:
            return {'error': 'Not enrolled'}
        
        progress = request.env['lms.lesson.progress'].search([
            ('enrollment_id', '=', enrollment.id),
            ('lesson_id', '=', lesson_id)
        ], limit=1)
        
        if progress:
            update_vals = {}
            if 'video_position' in progress_data:
                update_vals['video_position'] = progress_data['video_position']
            if 'time_spent' in progress_data:
                update_vals['time_spent'] = progress.time_spent + progress_data['time_spent']
            if 'completion_rate' in progress_data:
                update_vals['completion_rate'] = progress_data['completion_rate']
            
            progress.write(update_vals)
        
        return {'success': True}
    
    @http.route('/my/certificates', type='http', auth='user', website=True)
    def my_certificates(self, **kwargs):
        """Student's certificates"""
        user = request.env.user
        
        certificates = request.env['lms.certificate'].search([
            ('student_id', '=', user.id),
            ('state', '=', 'issued')
        ], order='issue_date desc')
        
        values = {
            'certificates': certificates,
            'page_name': 'my_certificates',
        }
        
        return request.render('cloud_lms.portal_my_certificates', values)
    
    @http.route('/my/certificate/<int:cert_id>/download', type='http', auth='user')
    def download_certificate(self, cert_id, **kwargs):
        """Download certificate PDF"""
        user = request.env.user
        
        certificate = request.env['lms.certificate'].browse(cert_id)
        
        if certificate.student_id.id != user.id:
            raise AccessError(_('You can only download your own certificates.'))
        
        # Increment download count
        certificate.action_download()
        
        # Generate and return PDF
        report = request.env.ref('cloud_lms.action_report_certificate')
        pdf, _ = report._render_qweb_pdf([cert_id])
        
        pdfhttpheaders = [
            ('Content-Type', 'application/pdf'),
            ('Content-Length', len(pdf)),
            ('Content-Disposition', f'attachment; filename="Certificate_{certificate.certificate_number}.pdf"')
        ]
        
        return request.make_response(pdf, headers=pdfhttpheaders)
    
    # ===== INSTRUCTOR DASHBOARD =====
    
    @http.route('/my/teaching', type='http', auth='user', website=True)
    def my_teaching(self, **kwargs):
        """Instructor's teaching dashboard"""
        user = request.env.user
        
        # Get instructor's courses
        courses = request.env['lms.course'].search([
            ('instructor_id', '=', user.id)
        ], order='create_date desc')
        
        # Calculate statistics
        total_students = sum(courses.mapped('enrollment_count'))
        total_lessons = sum(courses.mapped('lesson_count'))
        total_quizzes = request.env['lms.quiz'].search_count([
            ('course_id', 'in', courses.ids)
        ])
        
        # Recent enrollments
        recent_enrollments = request.env['lms.enrollment'].search([
            ('course_id', 'in', courses.ids)
        ], order='create_date desc', limit=10)
        
        # Pending quiz grading
        pending_grading = request.env['lms.quiz.attempt'].search([
            ('quiz_id.course_id', 'in', courses.ids),
            ('state', '=', 'waiting_grade')
        ])
        
        values = {
            'courses': courses,
            'total_students': total_students,
            'total_courses': len(courses),
            'total_lessons': total_lessons,
            'total_quizzes': total_quizzes,
            'recent_enrollments': recent_enrollments,
            'pending_grading': pending_grading,
            'page_name': 'my_teaching',
        }
        
        return request.render('cloud_lms.portal_my_teaching', values)
    
    @http.route('/my/teaching/course/<int:course_id>', type='http', auth='user', website=True)
    def teaching_course_detail(self, course_id, **kwargs):
        """Instructor's course management view"""
        user = request.env.user
        course = request.env['lms.course'].browse(course_id)
        
        if course.instructor_id.id != user.id:
            raise AccessError(_('You can only manage your own courses.'))
        
        # Get enrollments
        enrollments = request.env['lms.enrollment'].search([
            ('course_id', '=', course_id)
        ], order='create_date desc')
        
        # Group by state
        enrolled_count = len(enrollments.filtered(lambda e: e.state == 'enrolled'))
        in_progress_count = len(enrollments.filtered(lambda e: e.state == 'in_progress'))
        completed_count = len(enrollments.filtered(lambda e: e.state == 'completed'))
        
        # Get quiz attempts needing grading
        pending_grading = request.env['lms.quiz.attempt'].search([
            ('quiz_id.course_id', '=', course_id),
            ('state', '=', 'waiting_grade')
        ])
        
        # Get forum posts
        forum_posts = request.env['lms.forum.post'].search([
            ('course_id', '=', course_id)
        ], order='create_date desc', limit=10)
        
        values = {
            'course': course,
            'enrollments': enrollments,
            'enrolled_count': enrolled_count,
            'in_progress_count': in_progress_count,
            'completed_count': completed_count,
            'pending_grading': pending_grading,
            'forum_posts': forum_posts,
            'page_name': 'teaching_course',
        }
        
        return request.render('cloud_lms.portal_teaching_course', values)
    
    # ===== FORUM ROUTES =====
    
    @http.route('/my/courses/<int:course_id>/forum', type='http', auth='user', website=True)
    def course_forum(self, course_id, **kwargs):
        """Course discussion forum"""
        user = request.env.user
        
        # Check enrollment or instructor
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', course_id)
        ], limit=1)
        
        course = request.env['lms.course'].browse(course_id)
        is_instructor = course.instructor_id.id == user.id
        
        if not enrollment and not is_instructor:
            return request.redirect('/courses')
        
        # Get filter parameters
        post_type = kwargs.get('type', 'all')
        tag_id = kwargs.get('tag')
        search = kwargs.get('search', '')
        
        # Build domain
        domain = [
            ('course_id', '=', course_id),
            ('state', '=', 'published')
        ]
        
        if post_type != 'all':
            domain += [('post_type', '=', post_type)]
        
        if tag_id:
            domain += [('tag_ids', 'in', int(tag_id))]
        
        if search:
            domain += ['|', ('title', 'ilike', search), ('content', 'ilike', search)]
        
        # Get posts
        posts = request.env['lms.forum.post'].search(
            domain, order='is_pinned desc, last_activity_date desc'
        )
        
        # Get tags for this course
        tags = request.env['lms.forum.tag'].search([
            ('post_count', '>', 0)
        ])
        
        values = {
            'course': course,
            'posts': posts,
            'tags': tags,
            'post_type': post_type,
            'selected_tag': int(tag_id) if tag_id else None,
            'search': search,
            'is_instructor': is_instructor,
            'page_name': 'course_forum',
        }
        
        return request.render('cloud_lms.portal_course_forum', values)
    
    @http.route('/my/forum/post/<int:post_id>', type='http', auth='user', website=True)
    def forum_post_detail(self, post_id, **kwargs):
        """Forum post detail with replies"""
        user = request.env.user
        post = request.env['lms.forum.post'].browse(post_id)
        
        if not post.exists() or post.state != 'published':
            return request.not_found()
        
        # Check access
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', post.course_id.id)
        ], limit=1)
        
        is_instructor = post.course_id.instructor_id.id == user.id
        
        if not enrollment and not is_instructor:
            return request.redirect('/courses')
        
        # Increment view count
        post.action_increment_views()
        
        # Get replies
        replies = post.reply_ids.sorted(key=lambda r: (not r.is_best_answer, r.create_date))
        
        values = {
            'post': post,
            'replies': replies,
            'course': post.course_id,
            'is_instructor': is_instructor,
            'page_name': 'forum_post',
        }
        
        return request.render('cloud_lms.portal_forum_post', values)
    
    @http.route('/my/forum/post/create', type='http', auth='user', website=True, methods=['POST'])
    def create_forum_post(self, **kwargs):
        """Create a new forum post"""
        user = request.env.user
        course_id = int(kwargs.get('course_id'))
        
        # Check enrollment
        enrollment = request.env['lms.enrollment'].search([
            ('student_id', '=', user.id),
            ('course_id', '=', course_id)
        ], limit=1)
        
        course = request.env['lms.course'].browse(course_id)
        is_instructor = course.instructor_id.id == user.id
        
        if not enrollment and not is_instructor:
            raise AccessError(_('You must be enrolled to post.'))
        
        # Create post
        post = request.env['lms.forum.post'].create({
            'title': kwargs.get('title'),
            'content': kwargs.get('content'),
            'course_id': course_id,
            'lesson_id': int(kwargs.get('lesson_id')) if kwargs.get('lesson_id') else False,
            'post_type': kwargs.get('post_type', 'discussion'),
            'author_id': user.id,
        })
        
        return request.redirect(f'/my/forum/post/{post.id}')
    
    @http.route('/my/forum/reply/create', type='http', auth='user', website=True, methods=['POST'])
    def create_forum_reply(self, **kwargs):
        """Create a reply to a post"""
        user = request.env.user
        post_id = int(kwargs.get('post_id'))
        post = request.env['lms.forum.post'].browse(post_id)
        
        if post.is_locked:
            raise UserError(_('This post is locked.'))
        
        # Create reply
        reply = request.env['lms.forum.reply'].create({
            'content': kwargs.get('content'),
            'post_id': post_id,
            'author_id': user.id,
        })
        
        return request.redirect(f'/my/forum/post/{post_id}#reply-{reply.id}')
    
    @http.route('/my/forum/post/<int:post_id>/like', type='json', auth='user')
    def toggle_post_like(self, post_id, **kwargs):
        """Toggle like on post"""
        post = request.env['lms.forum.post'].browse(post_id)
        post.action_toggle_like()
        return {'success': True, 'like_count': post.like_count}
    
    @http.route('/my/forum/reply/<int:reply_id>/like', type='json', auth='user')
    def toggle_reply_like(self, reply_id, **kwargs):
        """Toggle like on reply"""
        reply = request.env['lms.forum.reply'].browse(reply_id)
        reply.action_toggle_like()
        return {'success': True, 'like_count': reply.like_count}
