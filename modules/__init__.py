from flask import Flask, g
import pymysql
import sys
from config import ( MYSQL_DB, MYSQL_HOST, MYSQL_PASSWORD, 
                    MYSQL_USER, MYSQL_PORT)

def get_db():
    ssl_ca_path = 'ca.pem'
    try:
        connection = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DB,
            cursorclass=pymysql.cursors.DictCursor,
            port=MYSQL_PORT,
            ssl={'ca': ssl_ca_path}
        )
        print("Successfully connected to the database!")
        return connection
    
    except Exception as e:
        print(f"Database connection failed: {str(e)}")
        return None

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'joshua'

    # Registering teardown function to close DB after each request
    app.teardown_appcontext(close_db)

    # Register blueprints and routes
    from .routes import views
    from .oauth import oauth_bp
    
    app.register_blueprint(views)
    app.register_blueprint(oauth_bp, url_prefix='/oauth')
    
    from .controllers.postjob_controller import postjob_blueprint
    app.register_blueprint(postjob_blueprint)
    
    from .controllers.employermain_controller import employermain_blueprint
    app.register_blueprint(employermain_blueprint)
    
    from .controllers.studentmain_controller import studentmain_blueprint
    app.register_blueprint(studentmain_blueprint)
    
    from .controllers.profilescontroller import profiles_blueprint
    app.register_blueprint(profiles_blueprint, url_prefix='/profiles')

    from.controllers.login_and_signup import signup
    app.register_blueprint(signup)
    
    # Configure Flask-Mail
    from .controllers.email_controller import configure_flask_mail
    configure_flask_mail(app)
    
    return app
