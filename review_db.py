from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from your_module import User, DB_CONFIG  # Replace 'your_module' with actual module name


# Establish database connection
connection_string = (
    f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
    f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)
engine = create_engine(connection_string, connect_args={'ssl': DB_CONFIG['ssl']})

# Create session
Session = sessionmaker(bind=engine)
session = Session()


# Create new user
new_user = User(
    username='test_user',
    email='test@example.com',
    password=generate_password_hash('password'),
    role='student'
)


# Add and commit user
session.add(new_user)
session.commit()


# Close session
session.close()