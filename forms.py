from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, PasswordField, SelectField, RadioField, HiddenField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from models import User, Quiz, Question, Answer


class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    first_name = StringField('First Name', validators=[Length(max=30)])
    last_name = StringField('Last Name', validators=[Length(max=30)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password_confirm = PasswordField('Confirm Password', 
                                   validators=[DataRequired(), EqualTo('password')])
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Choose a different one.')


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])


class ProfileForm(FlaskForm):
    first_name = StringField('First Name', validators=[Length(max=30)])
    last_name = StringField('Last Name', validators=[Length(max=30)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    bio = TextAreaField('Bio')
    avatar = StringField('Avatar URL')
    date_of_birth = DateField('Date of Birth')


class QuizForm(FlaskForm):
    def __init__(self, quiz, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.quiz = quiz
        
        # Dynamically add fields for each question
        for question in quiz.questions.all():
            field_name = f'question_{question.id}'
            
            if question.question_type == 'multiple_choice':
                choices = [(str(answer.id), answer.text) for answer in question.answers.all()]
                self._fields[field_name] = RadioField(
                    question.text,
                    choices=choices,
                    validators=[DataRequired()]
                )
            elif question.question_type == 'true_false':
                choices = [('true', 'True'), ('false', 'False')]
                self._fields[field_name] = RadioField(
                    question.text,
                    choices=choices,
                    validators=[DataRequired()]
                )
    
    def calculate_score(self):
        """Calculate the quiz score as a percentage"""
        if not self.validate():
            return 0
        
        total_questions = self.quiz.questions.count()
        if total_questions == 0:
            return 0
        
        correct_answers = 0
        
        for question in self.quiz.questions.all():
            field_name = f'question_{question.id}'
            user_answer = self.data.get(field_name)
            
            if question.question_type == 'multiple_choice':
                try:
                    answer = Answer.query.get(int(user_answer))
                    if answer and answer.is_correct:
                        correct_answers += 1
                except (ValueError, TypeError):
                    pass
            elif question.question_type == 'true_false':
                correct_answer = question.answers.filter_by(is_correct=True).first()
                if correct_answer:
                    if (user_answer == 'true' and correct_answer.text.lower() == 'true') or \
                       (user_answer == 'false' and correct_answer.text.lower() == 'false'):
                        correct_answers += 1
        
        return int((correct_answers / total_questions) * 100)