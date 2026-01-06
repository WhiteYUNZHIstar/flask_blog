from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import generate_csrf
from config import Config
from models import db, User, Post
from forms import RegisterForm, LoginForm, PostForm
from datetime import datetime

# 创建Flask应用实例
app = Flask(__name__)
app.config.from_object(Config)

# 初始化数据库
db.init_app(app)

# 初始化Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = '请先登录以访问此页面'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    """加载用户回调函数"""
    return User.query.get(int(user_id))


@app.context_processor
def inject_csrf_token():
    """注入CSRF token到所有模板"""
    return dict(csrf_token=generate_csrf)


# 首页路由 - 显示所有博客文章
@app.route('/')
def index():
    """首页：显示所有博客文章列表"""
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)


# 用户注册路由
@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # 创建新用户
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('注册成功！请登录', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('注册失败，请重试', 'error')
    
    return render_template('register.html', form=form)


# 用户登录路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # 查找用户
        user = User.query.filter_by(username=form.username.data).first()
        
        # 验证用户和密码
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f'欢迎回来，{user.username}！', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('login.html', form=form)


# 用户登出路由
@app.route('/logout')
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash('您已成功登出', 'info')
    return redirect(url_for('index'))


# 创建文章路由
@app.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    """创建新文章"""
    form = PostForm()
    if form.validate_on_submit():
        # 创建新文章
        post = Post(
            title=form.title.data,
            content=form.content.data,
            author_id=current_user.id
        )
        
        try:
            db.session.add(post)
            db.session.commit()
            flash('文章发布成功！', 'success')
            return redirect(url_for('post_detail', post_id=post.id))
        except Exception as e:
            db.session.rollback()
            flash('发布失败，请重试', 'error')
    
    return render_template('create_post.html', form=form)


# 文章详情路由
@app.route('/post/<int:post_id>')
def post_detail(post_id):
    """查看文章详情"""
    post = Post.query.get_or_404(post_id)
    return render_template('post.html', post=post)


# 编辑文章路由
@app.route('/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    """编辑文章"""
    post = Post.query.get_or_404(post_id)
    
    # 检查是否为文章作者
    if post.author_id != current_user.id:
        flash('您没有权限编辑此文章', 'error')
        return redirect(url_for('post_detail', post_id=post_id))
    
    form = PostForm()
    if form.validate_on_submit():
        # 更新文章
        post.title = form.title.data
        post.content = form.content.data
        post.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash('文章更新成功！', 'success')
            return redirect(url_for('post_detail', post_id=post.id))
        except Exception as e:
            db.session.rollback()
            flash('更新失败，请重试', 'error')
    else:
        # GET请求，填充表单
        form.title.data = post.title
        form.content.data = post.content
    
    return render_template('edit_post.html', form=form, post=post)


# 删除文章路由
@app.route('/delete/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    """删除文章"""
    post = Post.query.get_or_404(post_id)
    
    # 检查是否为文章作者
    if post.author_id != current_user.id:
        flash('您没有权限删除此文章', 'error')
        return redirect(url_for('post_detail', post_id=post_id))
    
    try:
        db.session.delete(post)
        db.session.commit()
        flash('文章已删除', 'success')
    except Exception as e:
        db.session.rollback()
        flash('删除失败，请重试', 'error')
    
    return redirect(url_for('index'))


# 运行应用
if __name__ == '__main__':
    # 确保数据库表已创建
    with app.app_context():
        db.create_all()
    
    app.run(debug=True, host='127.0.0.1', port=5000)
