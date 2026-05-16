from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3, uuid, re
from werkzeug.security import generate_password_hash, check_password_hash
from ai_engine import get_ai_answer
from database import init_db

app = Flask(__name__)
app.secret_key = "secret123"

init_db()

def strong_password(p):
    return len(p)>=6 and re.search(r"[A-Z]",p) and re.search(r"[a-z]",p) and re.search(r"[0-9]",p)

# LOGIN
@app.route("/",methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]

        conn=sqlite3.connect("healthcare.db")
        c=conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?",(u,))
        data=c.fetchone()
        conn.close()

        if data and check_password_hash(data[0],p):
            session["user"]=u
            session["chat_id"]=str(uuid.uuid4())
            return redirect("/chat")

        return render_template("login.html",error="Invalid login")

    return render_template("login.html")

# REGISTER
@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        u=request.form["username"]
        e=request.form["email"]
        ph=request.form["phone"]
        pw=request.form["password"]

        if not strong_password(pw):
            return render_template("register.html",error="Weak password")

        conn=sqlite3.connect("healthcare.db")
        c=conn.cursor()

        c.execute("SELECT * FROM users WHERE username=?",(u,))
        if c.fetchone():
            return render_template("register.html",error="User exists")

        c.execute("INSERT INTO users VALUES(NULL,?,?,?,?)",
                  (u,e,ph,generate_password_hash(pw)))
        conn.commit()
        conn.close()

        return render_template("register.html",success="Registered successfully")

    return render_template("register.html")

# CHAT PAGE
@app.route("/chat")
def chat():
    if "user" not in session:
        return redirect("/")

    conn=sqlite3.connect("healthcare.db")
    c=conn.cursor()

    c.execute("""
    SELECT DISTINCT session_id 
    FROM chats WHERE username=?
    """,(session["user"],))

    chats=c.fetchall()
    conn.close()

    return render_template("chat.html",user=session["user"],chats=chats)

# ASK
@app.route("/ask",methods=["POST"])
def ask():
    msg=request.json["msg"]
    chat_id=session.get("chat_id")

    reply=get_ai_answer(msg)

    conn=sqlite3.connect("healthcare.db")
    c=conn.cursor()

    c.execute("""
    INSERT INTO chats(username,session_id,message,reply)
    VALUES(?,?,?,?)
    """,(session["user"],chat_id,msg,reply))

    conn.commit()
    conn.close()

    return jsonify({"reply":reply})

# LOAD CHAT
@app.route("/get_chat/<cid>")
def get_chat(cid):
    conn=sqlite3.connect("healthcare.db")
    c=conn.cursor()
    c.execute("SELECT message,reply FROM chats WHERE session_id=?",(cid,))
    data=c.fetchall()
    conn.close()
    return jsonify(data)

# NEW CHAT
@app.route("/new_chat")
def new_chat():
    session["chat_id"]=str(uuid.uuid4())
    return redirect("/chat")

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__=="__main__":
    app.run(debug=True)