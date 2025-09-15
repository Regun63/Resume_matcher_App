from flask import Blueprint,render_template,request
from controllers.resume_controller import upload_resume

resume_bp=Blueprint('resume_bp',__name__)

@resume_bp.route("/")
def match_resume():
    return render_template("matchResume.html")

@resume_bp.route("/upload",methods=["POST"])
def upload():
    if request.method=='POST':
        return upload_resume()