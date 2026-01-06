from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from models import User


class RegisterForm(FlaskForm):
    """用户注册表单"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(min=3, max=20, message='用户名长度必须在3-20个字符之间')
    ])
    email = StringField('邮箱', validators=[
        DataRequired(message='请输入邮箱'),
        Email(message='请输入有效的邮箱地址')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码'),
        Length(min=6, message='密码长度至少6个字符')
    ])
    confirm_password = PasswordField('确认密码', validators=[
        DataRequired(message='请确认密码'),
        EqualTo('password', message='两次输入的密码不一致')
    ])
    submit = SubmitField('注册')
    
    def validate_username(self, username):
        """验证用户名是否已存在"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('该用户名已被使用，请选择其他用户名')
    
    def validate_email(self, email):
        """验证邮箱是否已存在"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('该邮箱已被注册，请使用其他邮箱')


class LoginForm(FlaskForm):
    """用户登录表单"""
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码')
    ])
    submit = SubmitField('登录')


class PostForm(FlaskForm):
    """文章表单"""
    title = StringField('标题', validators=[
        DataRequired(message='请输入文章标题'),
        Length(max=200, message='标题长度不能超过200个字符')
    ])
    content = TextAreaField('内容', validators=[
        DataRequired(message='请输入文章内容')
    ])
    submit = SubmitField('发布')
