
from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, request, url_for

from app.models import Course, Department, Lecturer
from app.services import admin_service
from . import render_template_or_stub


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.get('')
def dashboard():
    dashboard_data = admin_service.get_dashboard_data()
    return render_template_or_stub(
        'admin/dashboard.html',
        title='Bảng điều khiển quản trị',
        subtitle='Tổng quan dữ liệu hệ thống.',
        stats=dashboard_data['stats'],
        recent_courses=dashboard_data['recent_courses'],
    )


@admin_bp.get('/courses')
def course_list():
    q = request.args.get('q', '', type=str).strip()
    courses = admin_service.search_courses_for_admin(q)
    return render_template_or_stub(
        'admin/courses.html',
        title='Quản lý học phần',
        subtitle='Danh sách học phần cho quản trị viên.',
        courses=courses,
        query=q,
    )


@admin_bp.route('/courses/create', methods=['GET', 'POST'])
def course_create():
    options = admin_service.get_course_form_options()
    if request.method == 'POST':
        course_code = (request.form.get('course_code') or '').strip()
        name_vi = (request.form.get('name_vi') or '').strip()
        if not course_code or not name_vi:
            flash('Mã học phần và tên học phần là bắt buộc.', 'error')
        elif Course.query.filter(Course.course_code == course_code).first():
            flash('Mã học phần đã tồn tại.', 'error')
        else:
            course = admin_service.create_course_from_form(request.form)
            flash('Đã tạo học phần mới.', 'success')
            return redirect(url_for('admin.course_edit', course_id=course.id))

    return render_template_or_stub(
        'admin/course_form.html',
        title='Tạo học phần',
        subtitle='Biểu mẫu tạo học phần mới.',
        course=None,
        form_mode='create',
        form_seed=admin_service.build_course_form_seed(None),
        **options,
    )


@admin_bp.route('/courses/<int:course_id>/edit', methods=['GET', 'POST'])
def course_edit(course_id: int):
    course = admin_service.get_course_for_edit(course_id)
    if course is None:
        abort(404)

    options = admin_service.get_course_form_options(exclude_course_id=course.id)

    if request.method == 'POST':
        course_code = (request.form.get('course_code') or '').strip()
        name_vi = (request.form.get('name_vi') or '').strip()
        duplicate_query = Course.query.filter(Course.course_code == course_code)
        duplicate = duplicate_query.filter(Course.id != course.id).first() if course_code else None

        if not course_code or not name_vi:
            flash('Mã học phần và tên học phần là bắt buộc.', 'error')
        elif duplicate:
            flash('Mã học phần đã tồn tại.', 'error')
        else:
            admin_service.update_course_from_form(course, request.form)
            flash('Đã cập nhật học phần.', 'success')
            return redirect(url_for('admin.course_edit', course_id=course.id))

    return render_template_or_stub(
        'admin/course_form.html',
        title=f'Sửa học phần {course.course_code}',
        subtitle='Biểu mẫu chỉnh sửa học phần.',
        course=course,
        form_mode='edit',
        form_seed=admin_service.build_course_form_seed(course),
        **options,
    )


@admin_bp.post('/courses/<int:course_id>/delete')
def course_delete(course_id: int):
    course = Course.query.get_or_404(course_id)
    admin_service.delete_course(course)
    flash('Đã xóa học phần.', 'success')
    return redirect(url_for('admin.course_list'))


@admin_bp.get('/lecturers')
def lecturer_list():
    q = request.args.get('q', '', type=str).strip()
    lecturers = admin_service.list_lecturers(q)
    return render_template_or_stub('admin/lecturers.html', title='Quản lý giảng viên', subtitle='Danh sách giảng viên trong hệ thống.', lecturers=lecturers, query=q)


@admin_bp.route('/lecturers/create', methods=['GET', 'POST'])
def lecturer_create():
    departments = admin_service.list_departments()
    if request.method == 'POST':
        full_name = (request.form.get('full_name') or '').strip()
        email = (request.form.get('email') or '').strip() or None
        if not full_name:
            flash('Họ tên giảng viên là bắt buộc.', 'error')
        elif email and Lecturer.query.filter(Lecturer.email == email.lower()).first():
            flash('Email này đã được sử dụng cho một giảng viên khác.', 'error')
        else:
            admin_service.create_lecturer_from_form(request.form)
            flash('Đã tạo giảng viên.', 'success')
            return redirect(url_for('admin.lecturer_list'))

    return render_template_or_stub('admin/lecturer_form.html', title='Tạo giảng viên', subtitle='Thêm giảng viên mới vào hệ thống.', lecturer=None, departments=departments, form_mode='create')


@admin_bp.route('/lecturers/<int:lecturer_id>/edit', methods=['GET', 'POST'])
def lecturer_edit(lecturer_id: int):
    lecturer = Lecturer.query.get_or_404(lecturer_id)
    departments = admin_service.list_departments()
    if request.method == 'POST':
        full_name = (request.form.get('full_name') or '').strip()
        email = (request.form.get('email') or '').strip().lower() or None
        email_query = Lecturer.query.filter(Lecturer.email == email)
        if lecturer.id:
            email_query = email_query.filter(Lecturer.id != lecturer.id)
        if not full_name:
            flash('Họ tên giảng viên là bắt buộc.', 'error')
        elif email and email_query.first():
            flash('Email này đã được sử dụng cho một giảng viên khác.', 'error')
        else:
            admin_service.update_lecturer_from_form(lecturer, request.form)
            flash('Đã cập nhật giảng viên.', 'success')
            return redirect(url_for('admin.lecturer_list'))

    return render_template_or_stub('admin/lecturer_form.html', title=f'Sửa giảng viên {lecturer.full_name}', subtitle='Chỉnh sửa thông tin giảng viên.', lecturer=lecturer, departments=departments, form_mode='edit')


@admin_bp.post('/lecturers/<int:lecturer_id>/delete')
def lecturer_delete(lecturer_id: int):
    lecturer = Lecturer.query.get_or_404(lecturer_id)
    ok, message = admin_service.delete_lecturer(lecturer)
    flash(message, 'success' if ok else 'error')
    return redirect(url_for('admin.lecturer_list'))


@admin_bp.get('/departments')
def department_list():
    q = request.args.get('q', '', type=str).strip()
    departments = admin_service.list_departments(q)
    return render_template_or_stub('admin/departments.html', title='Quản lý khoa/viện', subtitle='Danh sách khoa/viện trong hệ thống.', departments=departments, query=q)


@admin_bp.route('/departments/create', methods=['GET', 'POST'])
def department_create():
    if request.method == 'POST':
        code = (request.form.get('code') or '').strip()
        name = (request.form.get('name') or '').strip()
        address = request.form.get('address')
        description = request.form.get('description')
        if not code or not name:
            flash('Mã và tên khoa/viện là bắt buộc.', 'error')
        elif Department.query.filter(Department.code == code.upper()).first():
            flash('Mã khoa/viện đã tồn tại.', 'error')
        else:
            admin_service.create_department_from_form(request.form)
            flash('Đã tạo khoa/viện.', 'success')
            return redirect(url_for('admin.department_list'))

    return render_template_or_stub('admin/department_form.html', title='Tạo khoa/viện', subtitle='Thêm khoa/viện mới vào hệ thống.', department=None, form_mode='create')


@admin_bp.route('/departments/<int:department_id>/edit', methods=['GET', 'POST'])
def department_edit(department_id: int):
    department = Department.query.get_or_404(department_id)
    if request.method == 'POST':
        code = (request.form.get('code') or '').strip()
        name = (request.form.get('name') or '').strip()
        code_query = Department.query.filter(Department.code == code.upper())
        if department.id:
            code_query = code_query.filter(Department.id != department.id)
        if not code or not name:
            flash('Mã và tên khoa/viện là bắt buộc.', 'error')
        elif code_query.first():
            flash('Mã khoa/viện đã tồn tại.', 'error')
        else:
            admin_service.update_department_from_form(department, request.form)
            flash('Đã cập nhật khoa/viện.', 'success')
            return redirect(url_for('admin.department_list'))

    return render_template_or_stub('admin/department_form.html', title=f'Sửa khoa/viện {department.name}', subtitle='Chỉnh sửa thông tin khoa/viện.', department=department, form_mode='edit')


@admin_bp.post('/departments/<int:department_id>/delete')
def department_delete(department_id: int):
    department = Department.query.get_or_404(department_id)
    ok, message = admin_service.delete_department(department)
    flash(message, 'success' if ok else 'error')
    return redirect(url_for('admin.department_list'))
