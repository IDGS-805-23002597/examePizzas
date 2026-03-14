from flask import Blueprint

pizzas = Blueprint('pizzas', __name__)

from . import routes