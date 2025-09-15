from flask import Flask, render_template, request
from  routes.resume_route import resume_bp
app = Flask(__name__)


app.register_blueprint(resume_bp)


if __name__ == "__main__":
    app.run(debug=True)
