from flask import render_template, request, redirect, url_for, flash
from . import pizzas
from models import db, Pedido
import forms
from datetime import datetime
import os


def calcular_precio_pizza(tamano, ingredientes, cantidad):

    precios = {
        "Chica": 40,
        "Mediana": 80,
        "Grande": 120
    }

    precio_ingredientes = len(ingredientes) * 10

    return (precios.get(tamano, 0) + precio_ingredientes) * cantidad


@pizzas.route("/", methods=["GET", "POST"])
@pizzas.route("/agregar", methods=["GET", "POST"])
def ordenar_pizza():

    pedido_form = forms.PedidoForm(request.form)

    pizzas_lista = []

    if os.path.exists("pizzas.txt"):
        with open("pizzas.txt", "r") as file:
            for line in file.readlines():
                data = line.strip().split(",")

                ingredientes = data[5].replace("|", ", ")

                pizzas_lista.append([
                    data[4],        
                    ingredientes,   
                    data[6],        
                    data[7]         
                ])

    if request.method == "POST" and pedido_form.validate():

        nombre = pedido_form.nombre.data
        direccion = pedido_form.direccion.data
        telefono = pedido_form.telefono.data
        tamano = pedido_form.tamano.data
        ingredientes = pedido_form.ingredientes.data
        num_pizzas = pedido_form.num_pizzas.data
        fecha_pedido = pedido_form.fecha_pedido.data

        subtotal = calcular_precio_pizza(tamano, ingredientes, num_pizzas)

        with open("pizzas.txt", "a") as file:
            file.write(
                f"{nombre},{direccion},{telefono},{fecha_pedido},{tamano},{'|'.join(ingredientes)},{num_pizzas},{subtotal}\n"
            )

        flash("Pizza agregada")

        return redirect(url_for("pizzas.ordenar_pizza"))

    hoy = datetime.now().date()

    ventas_dia = Pedido.query.filter(
        db.func.date(Pedido.fecha_pedido) == hoy
    ).all()

    total_dia = sum(p.total for p in ventas_dia)

    return render_template(
        "index.html",
        form=pedido_form,
        pizzas=pizzas_lista,
        ventas_dia=ventas_dia,
        total_dia=total_dia
    )


@pizzas.route("/quitar", methods=["POST"])
def quitar():

    indice = request.form.get("indice")

    if indice is not None and os.path.exists("pizzas.txt"):

        indice = int(indice)

        with open("pizzas.txt", "r") as file:
            pizzas_archivo = file.readlines()

        if 0 <= indice < len(pizzas_archivo):
            pizzas_archivo.pop(indice)

        with open("pizzas.txt", "w") as file:
            file.writelines(pizzas_archivo)

        flash("Pizza eliminada")

    return redirect(url_for("pizzas.ordenar_pizza"))


@pizzas.route("/terminar", methods=["POST"])
def terminar():

    total = 0
    cliente = {}
    fecha_pedido = None

    if os.path.exists("pizzas.txt"):

        with open("pizzas.txt", "r") as file:
            pizzas_archivo = file.readlines()

        for pizza in pizzas_archivo:

            datos = pizza.strip().split(",")

            nombre, direccion, telefono, fecha_pedido, _, _, _, subtotal = datos

            cliente = {
                "nombre": nombre,
                "direccion": direccion,
                "telefono": telefono
            }

            total += float(subtotal)

        fecha_pedido = datetime.strptime(fecha_pedido, "%Y-%m-%d")

        os.remove("pizzas.txt")

        pedido = Pedido(
            nombre=cliente["nombre"],
            direccion=cliente["direccion"],
            telefono=cliente["telefono"],
            fecha_pedido=fecha_pedido,
            total=total
        )

        db.session.add(pedido)
        db.session.commit()

        flash(f"Pedido terminado total ${total}")

    return redirect(url_for("pizzas.ordenar_pizza"))


@pizzas.route('/buscar', methods=['GET', 'POST'])
def buscar():

    pedidos = []
    pizzas_lista = []

    pedido_form = forms.PedidoForm(request.form)

    if os.path.exists("pizzas.txt"):
        with open("pizzas.txt", "r") as file:
            for line in file.readlines():
                data = line.strip().split(",")

                ingredientes = data[5].replace("|", ", ")

                pizzas_lista.append([
                    data[4],
                    ingredientes,
                    data[6],
                    data[7]
                ])

    hoy = datetime.now().date()

    ventas_dia = Pedido.query.filter(
        db.func.date(Pedido.fecha_pedido) == hoy
    ).all()

    total_dia = sum(p.total for p in ventas_dia)

    if request.method == 'POST':

        fecha_busqueda = request.form.get('fecha_busqueda')

        try:

            fecha = datetime.strptime(fecha_busqueda, "%Y-%m-%d").date()

            pedidos = Pedido.query.filter(
                db.func.date(Pedido.fecha_pedido) == fecha
            ).all()

        except:
            flash("Formato de fecha incorrecto")

    return render_template(
        "index.html",
        form=pedido_form,
        pizzas=pizzas_lista,
        ventas_dia=ventas_dia,
        total_dia=total_dia,
        pedidos=pedidos
    )