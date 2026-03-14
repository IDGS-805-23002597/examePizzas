from flask import Flask
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from models import db
from pizzas import pizzas


app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

csrf = CSRFProtect(app)

db.init_app(app)

app.register_blueprint(pizzas)

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5001)