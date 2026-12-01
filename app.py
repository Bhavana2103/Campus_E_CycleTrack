from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from config import Config
from database import get_db, init_db


app = Flask(__name__)
app.config.from_object(Config)

# Automatically initialize the database.
init_db(app.config["DATABASE"])


CATEGORIES = [
    "Computer / Laptop",
    "Mobile Phone",
    "Charger / Cable",
    "Lithium Battery",
    "Circuit Board",
    "Monitor / Display",
    "Keyboard / Mouse",
    "Printer",
    "Other"
]

CONDITIONS = [
    "Working",
    "Repairable",
    "Damaged",
    "Non-functional"
]


def suggest_disposal_route(category, condition):

    # Batteries require a dedicated authorized handling route.
    if category == "Lithium Battery":
        return "Authorized Recycling"

    # Working and repairable items should be assessed for reuse.
    if condition in ["Working", "Repairable"]:
        return "Refurbishment"

    # Certain items may contain recoverable components.
    if category in [
        "Circuit Board",
        "Computer / Laptop",
        "Mobile Phone",
        "Charger / Cable",
        "Keyboard / Mouse"
    ]:
        return "Component Reuse"

    return "Authorized Recycling"


@app.route("/")
def dashboard():

    search = request.args.get("search", "").strip()
    category_filter = request.args.get("category", "").strip()

    connection = get_db(app.config["DATABASE"])

    query = """
        SELECT * FROM ewaste_items
        WHERE 1=1
    """

    parameters = []

    if search:
        query += """
            AND (
                item_name LIKE ?
                OR location LIKE ?
                OR submitted_by LIKE ?
            )
        """

        value = f"%{search}%"

        parameters.extend([
            value,
            value,
            value
        ])

    if category_filter in CATEGORIES:
        query += " AND category = ?"
        parameters.append(category_filter)

    query += " ORDER BY id DESC"

    items = connection.execute(
        query,
        parameters
    ).fetchall()

    statistics = connection.execute("""
        SELECT
            COUNT(*) AS total_items,

            COALESCE(SUM(weight), 0)
                AS total_weight,

            COALESCE(SUM(
                CASE
                    WHEN disposal_route = 'Refurbishment'
                    THEN weight ELSE 0
                END
            ), 0) AS refurbishment_weight,

            COALESCE(SUM(
                CASE
                    WHEN disposal_route = 'Component Reuse'
                    THEN weight ELSE 0
                END
            ), 0) AS reuse_weight,

            COALESCE(SUM(
                CASE
                    WHEN disposal_route = 'Authorized Recycling'
                    THEN weight ELSE 0
                END
            ), 0) AS recycling_weight

        FROM ewaste_items
    """).fetchone()

    connection.close()

    return render_template(
        "dashboard.html",
        items=items,
        statistics=statistics,
        categories=CATEGORIES,
        search=search,
        category_filter=category_filter
    )


@app.route("/add", methods=["GET", "POST"])
def add_item():

    if request.method == "POST":

        item_name = request.form.get(
            "item_name", ""
        ).strip()

        category = request.form.get("category", "")

        weight_text = request.form.get("weight", "")

        condition = request.form.get("condition", "")

        location = request.form.get(
            "location", ""
        ).strip()

        submitted_by = request.form.get(
            "submitted_by", ""
        ).strip()

        # Validate required fields.
        if not all([
            item_name,
            category,
            weight_text,
            condition,
            location,
            submitted_by
        ]):
            flash(
                "Please complete all required fields.",
                "error"
            )
            return redirect(url_for("add_item"))

        if category not in CATEGORIES:
            flash("Invalid item category.", "error")
            return redirect(url_for("add_item"))

        if condition not in CONDITIONS:
            flash("Invalid item condition.", "error")
            return redirect(url_for("add_item"))

        # Validate weight.
        try:
            weight = float(weight_text)

            if weight <= 0 or weight > 100000:
                raise ValueError

        except ValueError:
            flash(
                "Please enter a valid weight in kilograms.",
                "error"
            )
            return redirect(url_for("add_item"))

        # Get disposal recommendation.
        disposal_route = suggest_disposal_route(
            category,
            condition
        )

        connection = get_db(app.config["DATABASE"])

        connection.execute("""
            INSERT INTO ewaste_items (
                item_name,
                category,
                weight,
                condition,
                location,
                submitted_by,
                disposal_route
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            item_name,
            category,
            weight,
            condition,
            location,
            submitted_by,
            disposal_route
        ))

        connection.commit()
        connection.close()

        flash(
            f"Item registered successfully! Suggested route: {disposal_route}",
            "success"
        )

        return redirect(url_for("dashboard"))

    return render_template(
        "add_item.html",
        categories=CATEGORIES,
        conditions=CONDITIONS
    )


@app.route("/items/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):

    connection = get_db(app.config["DATABASE"])

    connection.execute(
        "DELETE FROM ewaste_items WHERE id = ?",
        (item_id,)
    )

    connection.commit()
    connection.close()

    flash(
        "E-waste record deleted successfully.",
        "success"
    )

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)