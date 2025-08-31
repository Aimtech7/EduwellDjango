from flask import render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from sqlalchemy import or_
from app import app, db
from models import User, Course, Lesson, Enrollment, Progress, Quiz, Question, Answer, QuizAttempt
from forms import RegistrationForm, LoginForm, ProfileForm, QuizForm


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'Account created for {form.username.data}!', 'success')
        login_user(user)
        return redirect(url_for('dashboard'))
    return render_template('accounts/register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('accounts/login.html', form=form)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/dashboard')
@login_required
def dashboard():
    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    
    # Get course statistics
    total_enrollments = len(enrollments)
    completed_courses = len([e for e in enrollments if e.completed])
    in_progress_courses = total_enrollments - completed_courses
    
    # Get recent enrollments
    recent_enrollments = sorted(enrollments, key=lambda x: x.enrolled_at, reverse=True)[:5]
    
    # Get available courses (not enrolled)
    enrolled_course_ids = [e.course_id for e in enrollments]
    available_courses = Course.query.filter(
        Course.is_published == True,
        ~Course.id.in_(enrolled_course_ids)
    ).limit(6).all()
    
    return render_template('accounts/dashboard.html',
                         enrollments=enrollments,
                         total_enrollments=total_enrollments,
                         completed_courses=completed_courses,
                         in_progress_courses=in_progress_courses,
                         recent_enrollments=recent_enrollments,
                         available_courses=available_courses)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.email = form.email.data
        current_user.bio = form.bio.data
        current_user.avatar = form.avatar.data
        current_user.date_of_birth = form.date_of_birth.data
        current_user.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Your profile has been updated!', 'success')
        return redirect(url_for('profile'))
    return render_template('accounts/profile.html', form=form)


@app.route('/courses')
def course_catalog():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    difficulty = request.args.get('difficulty', '')
    
    query = Course.query.filter_by(is_published=True)
    
    # Search functionality
    if search:
        query = query.filter(
            or_(
                Course.title.contains(search),
                Course.description.contains(search),
                Course.instructor.has(User.username.contains(search))
            )
        )
    
    # Filter by difficulty
    if difficulty:
        query = query.filter_by(difficulty_level=difficulty)
    
    # Pagination
    courses = query.paginate(page=page, per_page=9, error_out=False)
    
    difficulty_choices = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced')
    ]
    
    return render_template('courses/catalog.html',
                         courses=courses,
                         search_query=search,
                         difficulty=difficulty,
                         difficulty_choices=difficulty_choices)


@app.route('/courses/<slug>')
def course_detail(slug):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    is_enrolled = False
    enrollment = None
    
    if current_user.is_authenticated:
        enrollment = Enrollment.query.filter_by(
            student_id=current_user.id,
            course_id=course.id
        ).first()
        is_enrolled = enrollment is not None
    
    lessons = course.lessons.order_by(Lesson.order).all()
    
    return render_template('courses/detail.html',
                         course=course,
                         lessons=lessons,
                         is_enrolled=is_enrolled,
                         enrollment=enrollment)


@app.route('/courses/<slug>/enroll')
@login_required
def enroll_course(slug):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    
    existing_enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id
    ).first()
    
    if existing_enrollment:
        flash(f'You are already enrolled in {course.title}.', 'info')
    else:
        enrollment = Enrollment(student_id=current_user.id, course_id=course.id)
        db.session.add(enrollment)
        db.session.commit()
        flash(f'Successfully enrolled in {course.title}!', 'success')
    
    return redirect(url_for('course_detail', slug=slug))


@app.route('/courses/<slug>/lesson/<int:lesson_id>')
@login_required
def lesson_detail(slug, lesson_id):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    
    # Check if user is enrolled
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id
    ).first()
    if not enrollment:
        flash('You must enroll in this course to access lessons.', 'error')
        return redirect(url_for('course_detail', slug=slug))
    
    # Get or create progress for this lesson
    progress = Progress.query.filter_by(
        student_id=current_user.id,
        lesson_id=lesson.id
    ).first()
    if not progress:
        progress = Progress(student_id=current_user.id, lesson_id=lesson.id)
        db.session.add(progress)
        db.session.commit()
    
    # Get previous and next lessons
    lessons = course.lessons.order_by(Lesson.order).all()
    lesson_index = next((i for i, l in enumerate(lessons) if l.id == lesson.id), None)
    previous_lesson = lessons[lesson_index - 1] if lesson_index and lesson_index > 0 else None
    next_lesson = lessons[lesson_index + 1] if lesson_index is not None and lesson_index < len(lessons) - 1 else None
    
    return render_template('courses/lesson.html',
                         course=course,
                         lesson=lesson,
                         progress=progress,
                         previous_lesson=previous_lesson,
                         next_lesson=next_lesson,
                         quiz=lesson.quiz,
                         enrollment=enrollment)


@app.route('/courses/<slug>/lesson/<int:lesson_id>/complete', methods=['POST'])
@login_required
def complete_lesson(slug, lesson_id):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    
    # Check enrollment
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id
    ).first()
    if not enrollment:
        flash('You must be enrolled in this course.', 'error')
        return redirect(url_for('course_detail', slug=slug))
    
    # Update progress
    progress = Progress.query.filter_by(
        student_id=current_user.id,
        lesson_id=lesson.id
    ).first()
    if progress and not progress.completed:
        progress.completed = True
        progress.completed_at = datetime.utcnow()
        db.session.commit()
        flash('Lesson marked as completed!', 'success')
        
        # Check if course is completed
        total_lessons = course.lessons.count()
        completed_lessons = Progress.query.filter_by(
            student_id=current_user.id,
            completed=True
        ).join(Lesson).filter(Lesson.course_id == course.id).count()
        
        if total_lessons == completed_lessons and not enrollment.completed:
            enrollment.completed = True
            enrollment.completed_at = datetime.utcnow()
            db.session.commit()
            flash(f'Congratulations! You have completed {course.title}!', 'success')
    
    return redirect(url_for('lesson_detail', slug=slug, lesson_id=lesson_id))


@app.route('/courses/<slug>/lesson/<int:lesson_id>/quiz', methods=['GET', 'POST'])
@login_required
def quiz_detail(slug, lesson_id):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    quiz = Quiz.query.filter_by(lesson_id=lesson.id).first_or_404()
    
    # Check enrollment
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id
    ).first()
    if not enrollment:
        flash('You must enroll in this course to take quizzes.', 'error')
        return redirect(url_for('course_detail', slug=slug))
    
    questions = quiz.questions.order_by(Question.order).all()
    previous_attempts = QuizAttempt.query.filter_by(
        student_id=current_user.id,
        quiz_id=quiz.id
    ).order_by(QuizAttempt.attempted_at.desc()).all()
    
    form = QuizForm(quiz)
    if form.validate_on_submit():
        score = form.calculate_score()
        passed = score >= quiz.pass_score
        
        # Create quiz attempt
        attempt = QuizAttempt(
            student_id=current_user.id,
            quiz_id=quiz.id,
            score=score,
            passed=passed
        )
        db.session.add(attempt)
        db.session.commit()
        
        if passed:
            flash(f'Congratulations! You passed with {score}%!', 'success')
        else:
            flash(f'You scored {score}%. You need {quiz.pass_score}% to pass.', 'warning')
        
        return redirect(url_for('quiz_detail', slug=slug, lesson_id=lesson_id))
    
    return render_template('courses/quiz.html',
                         course=course,
                         lesson=lesson,
                         quiz=quiz,
                         questions=questions,
                         form=form,
                         previous_attempts=previous_attempts)


# Template context processors
@app.context_processor
def inject_user():
    return dict(user=current_user)