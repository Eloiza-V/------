from flask_sqlalchemy import SQLAlchemy

# Единственный экземпляр SQLAlchemy для всей системы.
# Все сервисы импортируют этот объект и инициализируют его через db.init_app(app).
db = SQLAlchemy()
