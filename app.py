
from flask import Flask, render_template, request, redirect
from pymongo import MongoClient #comes from pyMongo library
from bson.objectid import ObjectId #MongoDB gives each task a unique ID This helps us delete / update specific task
from dotenv import load_dotenv
import os
load_dotenv()
#app = our Flask application
app = Flask(__name__)

# Connect MongoDB
client = MongoClient(os.getenv("MONGO_URI"))
db = client["todo_db"]
collection = db["tasks"]

@app.route("/")
def home():
    tasks = list(collection.find())
    return render_template("index.html", tasks=tasks)

#Runs when form is submitted, POST sending data securely
@app.route("/add", methods=["POST"])
def add():
    task = request.form.get("task")

    if task:
        collection.insert_one({
            "text": task,
            "done": False
        })

    return redirect("/")

@app.route("/delete/<id>")
def delete(id):
    collection.delete_one({"_id": ObjectId(id)})
    return redirect("/")

@app.route("/complete/<id>")
def complete(id):
    task = collection.find_one({"_id": ObjectId(id)})

    if task:
        collection.update_one(
            {"_id": ObjectId(id)},
            {"$set": {"done": not task["done"]}}
        )

    return redirect("/")

@app.route("/edit/<id>")
def edit_page(id):
    print("Editing ID:", id)
    task = collection.find_one({"_id": ObjectId(id)})
    return render_template("edit.html", task=task)

@app.route("/update/<id>", methods=["POST"])
def update(id):
    new_task = request.form.get("task")

    if new_task:
        collection.update_one(
            {"_id": ObjectId(id)},
            {
                "$set": {
                    "text": new_task,
                    "edited": True   
                }
            }
        )
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)